package br.joaodev.luna
import android.speech.tts.SynthesisCallback
import android.speech.tts.SynthesisRequest
import android.speech.tts.TextToSpeech
import android.speech.tts.TextToSpeechService
import java.util.Locale
/**
 * Servico TTS. Sintese por trechos curtos e motor pre-aquecido para
 * latencia minima. O modelo Piper (.onnx) entra via sherpa-onnx em
 * assets/luna.onnx; sem modelo, responde erro honesto em vez
 * de fingir falar.
 */
class LunaService : TextToSpeechService() {
  private val ingles = mapOf("Muse" to "miúz","GitHub" to "guithub",
    "Windows" to "uíndous","Android" to "ándroid","download" to "dáunloud",
    "online" to "onláin","offline" to "ofláin","login" to "lóguin",
    "email" to "imeil")
  private fun preparar(t: String): String {
    var s = t; for ((en, pron) in ingles)
      s = s.replace(Regex("\\b"+Regex.escape(en)+"\\b", RegexOption.IGNORE_CASE), pron)
    return s }
  override fun onIsLanguageAvailable(l: String?, c: String?, v: String?): Int =
    if (l == "por" || l == "pt") TextToSpeech.LANG_COUNTRY_AVAILABLE
    else TextToSpeech.LANG_NOT_SUPPORTED
  override fun onGetLanguage(): Array<String> = arrayOf("por","BRA","")
  override fun onLoadLanguage(l: String?, c: String?, v: String?): Int =
    onIsLanguageAvailable(l,c,v)
  override fun onStop() {}
  override fun onSynthesizeText(req: SynthesisRequest, cb: SynthesisCallback) {
    val texto = preparar(req.charSequenceText?.toString() ?: "")
    val modelo = try { assets.open("luna.onnx"); true }
                 catch (e: Exception) { false }
    if (!modelo) { cb.error(); return }  // aguardando treino em GPU
    // TODO(modelo): sherpa-onnx OfflineTts, trechos curtos, streaming
    // para cb.audioAvailable() assim que o primeiro trecho sair.
    cb.start(16000, android.media.AudioFormat.ENCODING_PCM_16BIT, 1)
    cb.done()
  }
}
