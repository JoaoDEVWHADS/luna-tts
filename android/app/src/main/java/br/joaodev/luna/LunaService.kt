package br.joaodev.luna
import android.media.AudioFormat
import android.speech.tts.SynthesisCallback
import android.speech.tts.SynthesisRequest
import android.speech.tts.TextToSpeech
import android.speech.tts.TextToSpeechService
import org.json.JSONObject
import kotlin.math.*

/**
 * Luna Android: mesmo modelo HMM parametrico do NVDA (assets/luna-hmm.json).
 * Sintese harmonica+ruido guiada pelo envelope mel de cada fonema,
 * trechos curtos, offline, latencia minima. Sem HTK.
 */
class LunaService : TextToSpeechService() {
  private val sr = 22050
  private var fonemas: JSONObject? = null
  private var f0Base = 195.0
  @Volatile private var parar = false
  private val ingles = mapOf("Muse" to "miúz","GitHub" to "guithub",
    "Windows" to "uíndous","Android" to "ándroid","NVDA" to "ene vê dê á",
    "download" to "dáunloud","online" to "onláin","offline" to "ofláin",
    "login" to "lóguin","email" to "imeil","Python" to "páithon",
    "software" to "sóftuer","streaming" to "istrímin","podcast" to "pódicast")
  private fun preparar(t: String): String {
    var s = t; for ((en, pron) in ingles)
      s = s.replace(Regex("\\b"+Regex.escape(en)+"\\b", RegexOption.IGNORE_CASE), pron)
    return s.lowercase() }
  private fun carregar() {
    if (fonemas != null) return
    val txt = assets.open("luna-hmm.json").bufferedReader().readText()
    val raiz = JSONObject(txt); fonemas = raiz.getJSONObject("fonemas")
    f0Base = raiz.optDouble("f0_mediana", 195.0) }
  private fun g2p(texto: String): List<String> {
    val out = mutableListOf<String>()
    for (palavra in Regex("[a-zà-ÿ]+|[.!?,;:]").findAll(preparar(texto)).map{it.value}) {
      if (palavra in listOf(".","!","?",",",";",":")) {
        out.add(if (palavra in listOf(".","!","?")) "pau" else "pau_c"); continue }
      val w = palavra; var i = 0; val fon = mutableListOf<String>()
      fun n() = if (i+1 < w.length) w[i+1].toString() else ""
      while (i < w.length) {
        val c = w[i].toString(); val nx = n()
        val dois = if (i+1 < w.length) w.substring(i, i+2) else ""
        when {
          dois == "ch" -> { fon.add("ʃ"); i++ }
          dois == "lh" -> { fon.add("ʎ"); i++ }
          dois == "nh" -> { fon.add("ɲ"); i++ }
          dois == "rr" -> { fon.add("x"); i++ }
          dois == "ão" -> { fon.add("ɐ̃"); fon.add("w̃"); i++ }
          c == "ç" -> fon.add("s")
          c == "c" -> fon.add(if (nx in listOf("e","i","é","í")) "s" else "k")
          c == "g" -> fon.add(if (nx in listOf("e","i","é","í")) "ʒ" else "g")
          c == "j" -> fon.add("ʒ")
          c == "x" -> fon.add("ʃ")
          c == "r" -> fon.add(when { i == 0 -> "x"
            nx == "" || nx !in "aeiouáéíóúâêôãõà".map{it.toString()} -> "R" // coda paulista
            else -> "ɾ" })
          c == "s" -> fon.add(if (i>0 && nx in "aeiouáéíóú".map{it.toString()}) "z" else "s")
          c == "z" -> fon.add(if (nx != "") "z" else "s")
          c == "l" -> fon.add(if (nx == "" || nx !in "aeiouáéíóú".map{it.toString()}) "w" else "l")
          c == "m" || c == "n" -> {
            if (nx in "aeiouáéíóú".map{it.toString()}) fon.add(c)
            else if (fon.isNotEmpty() && fon.last() in listOf("a","e","i","o","u","ɛ","ɔ"))
              fon[fon.size-1] = fon.last() + "̃" }
          c == "h" -> {}
          c == "q" -> { fon.add("k"); if (nx == "u") i++ }
          c in listOf("a","e","i","o","u","á","é","í","ó","ú","â","ê","ô","ã","õ","à") ->
            fon.add(mapOf("á" to "a","à" to "a","é" to "ɛ","ê" to "e","í" to "i",
              "ó" to "ɔ","ô" to "o","ú" to "u","ã" to "ɐ̃")[c] ?: c)
          c == "y" -> fon.add("i")
          else -> fon.add(c)
        }; i++ }
      for (j in 0 until fon.size-1) {
        if (fon[j] == "t" && fon[j+1] == "i") fon[j] = "tʃ"
        if (fon[j] == "d" && fon[j+1] == "i") fon[j] = "dʒ" }
      out.addAll(fon); out.add("_") }
    return out }
  private fun sintetizar(texto: String, velocidade: Double): ByteArray {
    carregar(); val fons = fonemas!!
    val seq = g2p(texto); val padrao = fons.getJSONObject("a")
    val amostras = ArrayList<Double>(); var fase = 0.0
    val rnd = java.util.Random(7)
    seq.forEachIndexed { idx, p ->
      val info = if (fons.has(p)) fons.getJSONObject(p) else padrao
      var dur = info.optDouble("dur", 5.0) / max(0.4, velocidade)
      if (p == "_") dur = min(dur, 2.0)
      val nAm = max(1, (dur * 256).roundToInt())
      val mel = info.getJSONArray("mel")
      val vozeado = info.optBoolean("vozeado", true)
      val f0 = f0Base * (1.08 - 0.16 * idx / max(1, seq.size))
      for (k in 0 until nAm) {
        val env = sin(PI * (k + 0.5) / nAm).pow(0.5)
        var v = 0.0
        if (vozeado && p != "pau" && p != "pau_c" && p != "_") {
          fase += 2 * PI * f0 / sr
          var h = 1
          while (h * f0 < 8000) {
            val melIdx = min(39, (40 * ln(1 + h * f0 / 700) /
              ln(1 + 11025.0 / 700)).toInt())
            val amp = exp(mel.optDouble(melIdx, -4.0)) / h
            v += amp * sin(h * fase); h++ }
          v *= 0.02
        } else if (p !in listOf("pau","pau_c","_")) {
          v = (rnd.nextDouble() * 2 - 1) * 0.12 }
        amostras.add(v * env) } }
    val pico = amostras.maxOfOrNull { abs(it) } ?: 1.0
    val bytes = ByteArray(amostras.size * 2)
    amostras.forEachIndexed { i, v ->
      val s = (v / max(pico, 1e-9) * 0.85 * 32767).toInt()
      bytes[2*i] = (s and 0xff).toByte(); bytes[2*i+1] = (s shr 8).toByte() }
    return bytes }
  override fun onIsLanguageAvailable(l: String?, c: String?, v: String?): Int =
    if (l == "por" || l == "pt") TextToSpeech.LANG_COUNTRY_AVAILABLE
    else TextToSpeech.LANG_NOT_SUPPORTED
  override fun onGetLanguage(): Array<String> = arrayOf("por","BRA","")
  override fun onLoadLanguage(l: String?, c: String?, v: String?): Int =
    onIsLanguageAvailable(l, c, v)
  override fun onStop() { parar = true }
  override fun onSynthesizeText(req: SynthesisRequest, cb: SynthesisCallback) {
    parar = false
    val texto = req.charSequenceText?.toString() ?: ""
    val velocidade = max(0.4, req.speechRate / 100.0)
    cb.start(sr, AudioFormat.ENCODING_PCM_16BIT, 1)
    for (trecho in texto.split(Regex("(?<=[.!?;:])\\s+"))) {
      if (parar) break
      if (trecho.isBlank()) continue
      val audio = sintetizar(trecho, velocidade)
      var off = 0
      while (off < audio.size && !parar) {
        val n = min(cb.maxBufferSize, audio.size - off)
        cb.audioAvailable(audio, off, n); off += n } }
    cb.done() }
}
