package org.socialeyes.pictogram

import org.socialeyes.pictogram.device.ScreenScale
import android.app.Activity
import android.os.Build
import android.util.DisplayMetrics
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.runtime.setValue
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put
import kotlinx.serialization.json.encodeToJsonElement
import kotlinx.serialization.json.putJsonObject
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.contentOrNull
import kotlinx.serialization.json.jsonPrimitive
import org.socialeyes.pictogram.log.Clocks
import org.socialeyes.pictogram.log.FrontCameraConfig
import org.socialeyes.pictogram.log.FrontCameraRecorder
import org.socialeyes.pictogram.log.MotionSensors
import org.socialeyes.pictogram.log.ScreenRect
import org.socialeyes.pictogram.log.SessionLog
import org.socialeyes.pictogram.log.TouchRecorder
import org.socialeyes.pictogram.neon.GazeStream
import org.socialeyes.pictogram.neon.NeonLink
import org.socialeyes.pictogram.study.Plan
import org.socialeyes.pictogram.study.Step
import org.socialeyes.pictogram.study.StudyJson
import org.socialeyes.pictogram.study.StudyPackage
import org.socialeyes.pictogram.study.flag
import java.io.File
import java.time.OffsetDateTime
import java.time.format.DateTimeFormatter

/** One participant running through the procedure. Owns the session log. */
class Session(
    val pkg: StudyPackage, val plan: Plan, val log: SessionLog,
    val camera: FrontCameraRecorder? = null, val sensors: MotionSensors? = null,
    /** The Neon recording this session started (neon.auto_record), if any. */
    val neon: NeonLink? = null,
) {
    val steps: List<Step> = pkg.steps
    val startNs: Long = Clocks.elapsedNs()
    val touches = TouchRecorder(log) { currentStep?.id ?: "" }

    /** Companion's live gaze, for the check after each validation (ValidationCheck); with the Neon only. */
    val gaze: GazeStream? = neon?.let { GazeStream(clockNs = Clocks::elapsedNs) }

    var stepIndex by mutableIntStateOf(0)
        private set

    val currentStep: Step? get() = steps.getOrNull(stepIndex)

    /** The participant's selfie from a profile_photo step. Memory only; cleared when the session ends. */
    var profilePhoto by mutableStateOf<ImageBitmap?>(null)

    /** Current sync code bit (0/1), driven by the sync patch; -1 before the first frame. */
    var syncLevel by mutableIntStateOf(-1)

    /** Window brightness 0-1 (display.brightness, or what a display_calibration step chose);
     *  null: the phone's own setting. SessionScreen applies it to the window. */
    var brightness by mutableStateOf(pkg.study.display.brightness?.toFloat())

    /** Where the on-screen tags are (screen px, whole tag images), once laid out (OnScreenTags). */
    var screenTagRects by mutableStateOf<Map<Int, ScreenRect>>(emptyMap())

    fun begin() {
        sensors?.start()
        gaze?.start()
        brightness?.let {
            val source = if ("display.brightness" in pkg.phoneFilled) "phone_model" else "study"
            log.event("display_setting", fields = arrayOf("brightness" to it, "source" to source))
        }
        startStep()
    }

    /** Stops the recorders that write their own files (and the Neon recording), before the log ends. */
    private fun stopRecorders(reason: String) {
        profilePhoto = null
        camera?.release() // closes the open video file
        sensors?.stop()
        gaze?.stop()
        neon?.stop(reason)
    }

    /** Leaves the current step. `reason`: `continue`, `done_button` or `time_limit`. */
    fun next(reason: String = "continue") {
        val step = currentStep ?: return
        log.event("step_end", fields = arrayOf("step_id" to step.id, "reason" to reason))
        stepIndex++
        startStep()
    }

    fun abort() {
        stopRecorders("aborted")
        log.finish("aborted")
    }

    /** The app went to the background: Android takes the camera away, so close the file cleanly. */
    fun pauseCamera() {
        camera?.takeIf { it.recording }?.stop()
    }

    /** Back in the foreground: carry on recording (in a new segment) if this step is recorded. */
    fun resumeCamera() {
        val step = currentStep ?: return
        if (!log.finished && camera?.config?.records(step.id) == true) camera.start()
    }

    private fun startStep() {
        val step = currentStep
        if (step == null) {
            stopRecorders("completed")
            log.finish("completed") // procedure without an end step
            return
        }
        // the researcher went on without the glasses: steps that only serve the eye tracker are
        // skipped, so the participant doesn't calibrate or tap dots for nothing (21 Oct review);
        // a demonstration study can keep them, to show an audience what they look like
        if (neon == null && pkg.study.neon.autoRecord && !pkg.study.neon.demoStepsWithoutGlasses &&
            step.type in EYE_TRACKER_STEPS) {
            log.event("step_skipped", fields = arrayOf("step_id" to step.id, "step_type" to step.type, "reason" to "no_eye_tracking"))
            stepIndex++
            startStep()
            return
        }
        log.event("step_start", fields = arrayOf("step_id" to step.id, "step_type" to step.type))
        neon?.mark("step_start ${step.id}")
        // front camera: record during the study's chosen steps only
        camera?.let { if (it.config.records(step.id) && step.type != "end") it.start() else if (it.recording) it.stop(wait = false) }
        if (step.type == "end") {
            stopRecorders("completed")
            log.finish("completed")
        }
    }

    companion object {
        const val FORMAT_VERSION = 1

        /** Steps that only make sense with the Neon recording. */
        val EYE_TRACKER_STEPS = setOf("marker_calibration", "validation", "display_calibration", "settings_test",
            "tag_ladder", "tag_bars")

        fun dataRoot(activity: Activity) = File(activity.getExternalFilesDir(null), "data")

        fun hasData(activity: Activity, studyId: String, participantId: String) =
            File(dataRoot(activity), "$studyId/$participantId").list()?.isNotEmpty() == true

        fun create(activity: Activity, pkg: StudyPackage, participantId: String, neon: NeonLink? = null): Session {
            val plan = pkg.loadPlan(participantId)
            val now = OffsetDateTime.now()
            val uid = participantId + "-" + now.format(DateTimeFormatter.ofPattern("yyyyMMdd'T'HHmmss"))
            val dir = File(dataRoot(activity), "${pkg.study.id}/$participantId/$uid")
            check(dir.mkdirs()) { "could not create $dir" }

            val cameraConfig = frontCameraConfig(pkg.study.logging)
            val logging = effectiveLogging(pkg.study.logging, cameraConfig != null)
            val meta = buildJsonObject {
                put("format", "socialeyes-session")
                put("format_version", FORMAT_VERSION)
                put("study_id", pkg.study.id)
                put("study_version", pkg.study.version)
                put("participant_id", participantId)
                put("group_key", plan.groupKey)
                pkg.packageSha256()?.let { put("package_sha256", it) }
                put("session_uid", uid)
                put("app_version", BuildConfig.VERSION_NAME)
                put("started_wall", now.format(DateTimeFormatter.ISO_OFFSET_DATE_TIME))
                put("clock", Clocks.snapshot())
                put("device", deviceInfo(activity))
                put("logging", logging)
                pkg.phoneSettings?.let { p ->
                    putJsonObject("phone_settings") {   // this phone model's tested settings filled the study's blanks
                        put("filled", JsonArray(pkg.phoneFilled.map(::JsonPrimitive)))
                        p.brightness?.let { put("brightness", it) }
                        p.sceneExposure?.let { put("scene_exposure", StudyJson.encodeToJsonElement(it)) }
                        put("source", p.source)
                    }
                }
            }
            val log = SessionLog(dir, meta, logTouches = logging.flag("touches", true))
            val camera = cameraConfig?.let { FrontCameraRecorder(activity, dir, log, it) }
            val sensors = if (logging.flag("sensors", false)) {
                val hz = (logging["sensor_hz"] as? JsonPrimitive)?.contentOrNull?.toDoubleOrNull()?.toInt() ?: 50
                MotionSensors(activity, log, hz)
            } else null
            neon?.attach(log, uid, pkg.study.neon.syncIntervalS)
            return Session(pkg, plan, log, camera, sensors, neon)
        }

        /**
         * The study's `logging:` section with what this app version can't record yet
         * switched off, so session.json says what was actually recorded.
         */
        private fun effectiveLogging(requested: JsonObject, frontCamera: Boolean): JsonObject {
            val out = LinkedHashMap(requested)
            out["screen_recording"] = SessionLog.toJson(false)
            if (!frontCamera) out["front_camera"] = buildJsonObject { put("enabled", false) }
            return JsonObject(out)
        }

        /** The study's logging.front_camera settings, or null if it is off. */
        private fun frontCameraConfig(logging: JsonObject): FrontCameraConfig? {
            val c = logging["front_camera"] as? JsonObject ?: return null
            if (!c.flag("enabled", false)) return null
            fun str(k: String) = (c[k] as? JsonPrimitive)?.contentOrNull
            val steps = c["steps"]
            return FrontCameraConfig(
                resolution = str("resolution") ?: "720p",
                fps = str("fps")?.toDoubleOrNull()?.toInt() ?: 30,
                bitrateMbps = str("bitrate_mbps")?.toDoubleOrNull() ?: 3.0,
                steps = if (steps is JsonPrimitive && steps.content == "all") null
                else (steps as? JsonArray)?.map { it.jsonPrimitive.content } ?: listOf("feed"),
                segmentS = str("segment_s")?.toDoubleOrNull()?.toInt() ?: 60,
            )
        }

        @Suppress("DEPRECATION") // getRealMetrics/defaultDisplay: the replacements need API 30
        private fun deviceInfo(activity: Activity): JsonObject {
            val display = activity.windowManager.defaultDisplay
            val dm = DisplayMetrics().also { display.getRealMetrics(it) }
            return buildJsonObject {
                put("manufacturer", Build.MANUFACTURER)
                put("model", Build.MODEL)
                put("android_sdk", Build.VERSION.SDK_INT)
                put("screen_width_px", dm.widthPixels)
                put("screen_height_px", dm.heightPixels)
                put("density_dpi", dm.densityDpi)
                // the ruler-checked dpi, which the analysis uses for millimetres (CAM-227), and the reported one
                put("xdpi", dm.xdpi * ScreenScale.factors(activity).first)
                put("ydpi", dm.ydpi * ScreenScale.factors(activity).second)
                put("xdpi_reported", dm.xdpi)
                put("ydpi_reported", dm.ydpi)
                put("screen_checked", ScreenScale.checkedAt(activity) != null)
                put("refresh_hz", display.refreshRate)
                put("font_scale", activity.resources.configuration.fontScale)
            }
        }
    }
}
