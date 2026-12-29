package br.joaodev.luna
import android.app.Activity; import android.os.Bundle; import android.widget.TextView
class MainActivity : Activity() {
  override fun onCreate(b: Bundle?) { super.onCreate(b)
    setContentView(TextView(this).apply {
      text = "Luna\n\nMotor de texto para fala em portugues brasileiro. " +
        "Selecione em Configuracoes > Acessibilidade > Saida de texto para fala.\n\n" +
        "Estado: aguardando modelo de voz treinado (Piper/VITS leve)."
      textSize = 18f; setPadding(48,48,48,48) }) }
}
