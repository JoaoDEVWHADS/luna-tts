import itertools, random
random.seed(42)
out=[]
def add(s):
    s=' '.join(s.split())
    if s not in out: out.append(s)

# Cotidiano combinatório natural
sujeitos=["A Maria","O Carlos","A Ana Paula","O Pedro","A Juliana","O Rafael","A Fernanda","O Lucas","A Camila","O Bruno","A Beatriz","O Felipe","A Larissa","O Thiago","A Mariana","O Gabriel","A Patrícia","O André","A Vanessa","O Rodrigo"]
acoes=[("comprou","um livro novo na livraria do centro"),("preparou","um café bem forte para a família inteira"),("visitou","a avó no domingo de manhã bem cedo"),("terminou","o trabalho antes do horário combinado"),("organizou","a mesa com papéis, canetas e cadernos"),("ligou","para a irmã para contar a novidade boa"),("guardou","as chaves na gaveta da cozinha"),("escolheu","uma camisa azul para usar na festa"),("levou","o cachorro para passear na praça perto de casa"),("escreveu","uma carta longa para um amigo distante"),("abriu","a janela para entrar um pouco de vento fresco"),("fechou","a porta com cuidado para não fazer barulho"),("buscou","as crianças na escola no fim da tarde"),("pagou","a conta de luz pelo aplicativo do banco"),("reservou","uma mesa para quatro pessoas no restaurante"),("separou","as roupas limpas para guardar no armário"),("consertou","a bicicleta velha que estava na garagem"),("plantou","flores amarelas no jardim da frente da casa"),("estudou","português e matemática durante toda a tarde"),("assistiu","a um filme brasileiro com os amigos no sábado")]
lugares=[""," antes de sair de casa"," com muita calma e atenção"," depois do almoço de domingo"," no começo da semana passada"," sem pressa nenhuma"," junto com toda a família"," durante as férias de verão"," no fim do dia de ontem"]
for s,(v,o) in itertools.product(sujeitos,acoes):
    add(f"{s} {v} {o}{random.choice(lugares)}.")
# isso gera 400; vamos limitar depois embaralhando por categoria

cat2=[]
# R de coda / paulista
r_words=["porta","carta","tarde","verde","perto","corpo","barco","parque","amor","flor","calor","valor","senhor","melhor","maior","menor","motor","doutor","professor","computador","interior","exterior","cantar","falar","trabalhar","estudar","morar","chegar","ficar","olhar","pensar","viver","comer","beber","correr","aprender","vender","perder","abrir","partir","dormir","sorrir","servir","círculo","árvore","número","música","público","fácil","difícil","possível","terrível","incrível"]
templates_r=["A palavra {w} aparece sempre nas conversas do interior paulista.","Ele falou {w} com o R bem arrastado e marcado.","Na frase de hoje, a palavra importante é {w}, preste atenção.","Repita devagar, com calma e clareza: {w}, {w}, {w}."]
for i,w in enumerate(r_words):
    cat2.append(templates_r[i%len(templates_r)].format(w=w))
frases_r=["A porta verde da casa da esquina ficou aberta a tarde inteira.","O amor verdadeiro aparece nos gestos simples de cada dia.","Meu professor de português mora no interior e fala com R arrastado.","O motor do carro fez um barulho estranho na estrada de terra.","Ela vai trabalhar, estudar e cantar durante todo o ano que vem.","O senhor de chapéu comprou flores para a esposa no mercado.","Perto do parque tem um barco azul parado na beira do rio.","A carta chegou tarde, mas trouxe uma notícia muito boa.","Verde, amarelo, azul e branco são as cores da bandeira do Brasil.","O corpo precisa de descanso, água fresca e comida de verdade.","É melhor chegar cedo do que correr e perder o ônibus.","O computador novo chegou ontem e já está funcionando bem.","Cantar, dançar, sorrir e viver são verbos bonitos de conjugar.","A árvore grande do quintal faz sombra para a casa toda.","O valor do aluguel subiu de novo neste mês de dezembro.","Doutor, o senhor pode repetir a receita mais devagar, por favor?"]
cat2+=frases_r

# Vogais nasais, fonemas, encontros
cat3=[]
nasais=["manhã","amanhã","coração","atenção","informação","educação","nação","solução","pão","mão","irmão","verão","inverno","caminho","vizinho","sozinho","tamanho","banho","sonho","ninho","olho","folha","trabalho","conselho","espelho","joelho","vermelho","orelha","abelha","galinha","cozinha","farinha","rainha","linha","vinho","pinho"]
for i,w in enumerate(nasais):
    cat3.append([f"A palavra {w} tem um som nasal bem brasileiro e bonito.",f"Ela disse {w} bem devagar para todo mundo entender direito.",f"Na lista de hoje aparece {w}, junto com outras palavras novas."][i%3])
encontros=["prato branco, pedra grande, livro aberto, cravo e canela","blusa azul, clima quente, floresta verde, globo terrestre","trem rápido, dragão forte, criança feliz, grande abraço","planta nova, blusa limpa, classe cheia, flauta doce","brisa leve, príncipe gentil, frango assado, grama verde","xícara cheia, chave antiga, janela aberta, gente boa","queijo fresco, quente e gostoso, guerra e paz, guitarra nova","exemplo claro, exame difícil, exercício feito, próximo passo","zebra listrada, zero absoluto, zona rural, luz acesa","casa limpa, mesa posta, rosa vermelha, vaso quebrado","chaveiro novo, chuveiro quente, chapéu bonito, chocolate quente","janela fechada, gente reunida, jantar servido, jogo terminado","olho aberto, folha seca, milho verde, palha seca","banho tomado, sonho bonito, ninho vazio, caminho longo","guerra antiga, guitarra afinada, água limpa, língua portuguesa","quatro amigos, quando chegar, quase pronto, quadro branco"]
for e in encontros:
    cat3.append(f"Repita com atenção cada som desta lista: {e}.")
    cat3.append(f"Na aula de pronúncia de hoje, treinamos assim: {e}.")

# Números, datas, horas, preços
cat4=[]
nums=["zero","um","dois","três","quatro","cinco","seis","sete","oito","nove","dez","onze","doze","treze","quatorze","quinze","dezesseis","dezessete","dezoito","dezenove","vinte","vinte e um","vinte e cinco","trinta","trinta e três","quarenta","quarenta e oito","cinquenta","cinquenta e sete","sessenta","setenta e dois","oitenta","oitenta e nove","noventa","noventa e nove","cem","cento e vinte","duzentos e cinquenta","trezentos e setenta e cinco","quinhentos","setecentos e quarenta","mil","mil e duzentos","dois mil e vinte e seis","dez mil","cem mil","um milhão"]
for i in range(0,len(nums),4):
    cat4.append("Contando devagar, sem pular nenhum número: "+", ".join(nums[i:i+4])+".")
meses=["janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"]
dias=["primeiro","dois","três","cinco","sete","dez","doze","quinze","dezoito","vinte","vinte e três","vinte e nove","trinta e um"]
for m in meses:
    for d in dias[::4]:
        cat4.append(f"O compromisso ficou marcado para o dia {d} de {m}, sem falta.")
horas=["seis da manhã","sete e quinze","oito e meia","nove e quarenta e cinco","dez horas em ponto","meio-dia e meia","uma e vinte da tarde","três e cinquenta","cinco e dez da tarde","sete da noite","oito e trinta","nove e cinquenta e cinco","dez e meia da noite","meia-noite em ponto"]
for h in horas:
    cat4.append(f"A reunião de amanhã começa às {h}, chegue um pouco antes.")
    cat4.append(f"Que horas são agora? São {h}, mais ou menos.")
precos=["dez reais","vinte e cinco reais e cinquenta centavos","quarenta e nove reais e noventa centavos","cem reais","cento e oitenta e nove reais","trezentos e cinquenta reais","mil reais","mil duzentos e cinquenta reais","dois mil e quinhentos reais","três mil reais por mês","cinco mil e setecentos reais","nove reais e noventa e nove centavos"]
for p in precos:
    cat4.append(f"O preço total da compra ficou em {p}, com desconto aplicado.")
    cat4.append(f"Ela pagou {p} no cartão e guardou o comprovante na bolsa.")
for pct in ["cinco","dez","quinze","vinte e cinco","cinquenta","setenta e cinco","noventa","cem"]:
    cat4.append(f"A bateria do celular está em {pct} por cento, carregue logo.")
    cat4.append(f"O desconto de hoje é de {pct} por cento em toda a loja.")

# Pontuação, entonação, listas, perguntas
cat5=[]
perguntas=["Você já almoçou hoje ou ainda está com fome?","Onde você guardou as chaves da porta da frente?","Que horas o ônibus passa aqui na esquina?","Você prefere café com leite ou café puro e forte?","Quem ligou para você ontem à noite tão tarde?","Por que a reunião foi adiada para a semana que vem?","Como você chegou em casa com tanta chuva ontem?","Quando começa o curso novo de informática básica?","Qual é o seu livro favorito de todos os tempos?","Você consegue me ajudar com esta caixa pesada?","A farmácia fica perto da praça ou do mercado?","Ele vem para a festa de aniversário no sábado?","Você ouviu o barulho estranho vindo da cozinha?","Quanto custa a passagem de ônibus para a cidade vizinha?","Por onde a gente chega mais rápido ao hospital?"]
cat5+=perguntas
excl=["Que notícia maravilhosa, parabéns pela conquista de hoje!","Cuidado com o degrau, olhe bem onde você pisa!","Feliz aniversário, muita saúde, paz e alegria sempre!","Que dia lindo para passear no parque com a família!","Atenção, o ônibus já está chegando no ponto agora!","Parabéns pelo trabalho, ficou realmente muito bem feito!","Nossa, que bolo gostoso, quem fez essa receita boa?","Vamos logo, o filme já vai começar daqui a pouco!","Que sorte a nossa, o sol apareceu depois da chuva!","Muito obrigada pela ajuda, você foi muito gentil comigo!"]
cat5+=excl
listas=["Na feira comprei banana, maçã, laranja, mamão, abacaxi e melancia.","Para o bolo precisamos de farinha, açúcar, ovos, leite e manteiga.","As cores do arco-íris são vermelho, laranja, amarelo, verde, azul e violeta.","Na mochila tem caderno, lápis, borracha, régua e um livro grosso.","Os dias da semana são segunda, terça, quarta, quinta, sexta, sábado e domingo.","Ela gosta de música, cinema, teatro, leitura e passeios no parque.","No mercado faltou arroz, feijão, café, açúcar, óleo e sal grosso.","As estações do ano são primavera, verão, outono e inverno."]
cat5+=listas
for q in perguntas:
    cat5.append(q.replace("?","")+", me responde com calma, por favor?")

# Leitor de tela / interface
cat6=[]
ui=["botão confirmar","botão cancelar","caixa de seleção marcada","caixa de seleção desmarcada","campo de edição vazio","lista de arquivos","pasta documentos","menu principal aberto","janela de diálogo","barra de progresso","link visitado","título de nível um","tabela com três colunas","imagem sem descrição","área de texto editável","botão de opção selecionado","guia configurações","painel de controle","área de notificação","ícone da área de trabalho"]
for u in ui:
    cat6.append(f"{u.capitalize()}, pressione Enter para abrir e continuar.")
    cat6.append(f"Atenção: {u}, use as setas do teclado para navegar.")
frases_ui=["Arquivo salvo com sucesso na pasta documentos do computador.","Você tem três mensagens novas e duas ligações perdidas hoje.","A página terminou de carregar, use as setas para ler o conteúdo.","Senha incorreta, tente novamente ou recupere sua conta agora.","Download concluído, o arquivo está pronto para ser aberto.","Conexão com a internet perdida, verifique o roteador da sala.","Atualização disponível, reinicie o aparelho para concluir a instalação.","Mensagem enviada, a pessoa recebeu e já visualizou o texto.","Alarme programado para as seis horas da manhã de amanhã.","Bateria fraca, conecte o carregador o quanto antes, por favor."]
cat6+=frases_ui

# Inglês como inglês (texto normal; dicionário de pronúncia no projeto)
cat7=[]
ingles=["Muse","GitHub","Windows","Android","NVDA","download","online","offline","login","software","hardware","notebook","smartphone","headset","streaming","podcast","browser","email","site","delivery","JavaScript","Python","Kotlin","Wi-Fi","USB","Zoom","Pix","upload","check-in","shopping","loading","logout"]
for w in ingles:
    cat7.append(f"Abri o {w} hoje cedo e funcionou tudo direitinho, sem erro.")
    cat7.append(f"A palavra {w} se fala em inglês, não em português, preste atenção.")
frases_en=["O Muse me ajudou a organizar as tarefas do dia inteiro.","Publiquei o código novo no GitHub e o teste passou verde.","O Windows atualizou durante a noite e reiniciou sozinho.","Meu Android recebeu a atualização nova nesta manhã de terça.","O NVDA leu a tela inteira sem travar nenhuma vez.","Faça o download do arquivo e abra quando terminar tudo.","Estou online agora, pode mandar a mensagem quando quiser.","Sem internet, o aplicativo continua funcionando offline normalmente.","Faça login com seu email e sua senha de sempre.","Este software é leve, rápido e não trava o computador.","O hardware novo chegou e já foi instalado na máquina.","Levei o notebook para a aula e a bateria durou o dia todo.","Troquei de smartphone e passei todos os contatos para o novo.","O headset novo tem microfone bom e som bem limpo.","Assisti ao streaming da aula ao vivo pelo celular ontem.","Ouvi um podcast sobre tecnologia enquanto caminhava no parque.","O browser abriu a página rápido, sem propaganda nenhuma.","Recebi um email importante da empresa hoje de manhã cedo.","O site da loja está fora do ar desde ontem à noite.","O delivery chegou em vinte minutos, comida ainda quentinha."]
cat7+=frases_en

# Maiúsculas e soletração
cat8=[]
nomes=["JOÃO","MARIA","BRASIL","BAHIA","SÃO PAULO","ITAPETINGA","LUNA","NVDA","ATENÇÃO","IMPORTANTE","URGENTE","CONFIRMADO","CANCELADO","APROVADO"]
for n in nomes:
    cat8.append(f"A palavra em letras maiúsculas na tela é {n}, leia com atenção.")
soletrar=["joão","maria","brasil","luna","casa","livro","escola","trabalho","família","amigo","cidade","estrada","janela","telefone","computador"]
for w in soletrar:
    letras=", ".join(list(w.upper()))
    cat8.append(f"Soletrando a palavra {w}, letra por letra: {letras}.")

# Narrativas médias variadas
cat9=[]
hist=["Era uma vez uma menina que morava numa casa pequena perto do rio e gostava de ouvir histórias antes de dormir.",
"O trem partiu da estação bem cedo, levando gente de todo tipo para cidades grandes e pequenas do interior.",
"Na feira de sábado, as barracas coloridas vendiam frutas, verduras, queijos, doces e flores fresquinhas do campo.",
"O velho pescador acordava antes do sol nascer e preparava a rede com calma, assobiando uma música antiga.",
"A biblioteca da escola ganhou livros novos e as crianças correram para escolher as histórias mais bonitas.",
"Depois da chuva forte, o céu abriu um arco-íris enorme sobre as montanhas verdes da região inteira.",
"A receita da avó levava farinha, ovos caipiras, leite fresco e um segredo que ninguém da família conhecia.",
"O ônibus da linha nova passa de meia em meia hora e para bem na frente do hospital da cidade.",
"Ela estudou durante meses, fez todas as provas com calma e finalmente conseguiu a vaga que tanto queria.",
"O jardim da praça central foi reformado com bancos novos, árvores plantadas e uma fonte bem no meio."]
for h in hist:
    cat9.append(h)
    cat9.append(h.replace("Era uma vez","Contam que era uma vez") if h.startswith("Era") else "Ouça com atenção esta história curta: "+h[0].lower()+h[1:])

# Montagem: cotidiano limitado a 260, resto inteiro
random.shuffle(out)
final = out[:260] + cat2 + cat3 + cat4 + cat5 + cat6 + cat7 + cat8 + cat9
# deduplicar mantendo ordem
seen=set(); uniq=[]
for s in final:
    if s not in seen:
        seen.add(s); uniq.append(s)
print(len(uniq))
for s in uniq: print(s)
