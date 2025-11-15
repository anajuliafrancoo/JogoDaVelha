import pygame
import sys
import random

pygame.init()

# Configurações iniciais
largura, altura = 600, 700
janela = pygame.display.set_mode((largura, altura), pygame.RESIZABLE)
pygame.display.set_caption("Jogo da Velha - Conto de Fadas")

# Recursos
fundo_img_original = pygame.image.load("fundo_castelo.jpg")
fundo_img = pygame.transform.scale(fundo_img_original, (largura, altura))
pygame.mixer.music.load("musica_fundo.mp3")
pygame.mixer.music.play(-1)
som_click = pygame.mixer.Sound("click.wav")
som_vitoria = pygame.mixer.Sound("vitoria.wav")

# Cores e fontes
branco = (255, 255, 255)
roxo_escuro = (75, 0, 130)
fonte_titulo = pygame.font.SysFont("Comic Sans MS", 70)
fonte = pygame.font.Font(None, 80)
fonte_marca = pygame.font.Font(None, 30)

# Variáveis globais
tabuleiro = ["" for _ in range(9)]
estado = "menu"
particulas = []
placar_jogador = 0
placar_ia = 0
dificuldade = None
mensagem_vencedor = ""
jogador_atual = "X"

# Funções
def desenhar_particulas():
    cores = [(255, 255, 255), (255, 182, 193), (75, 0, 130), (135, 206, 250)]
    for p in particulas:
        pygame.draw.circle(janela, random.choice(cores), (p[0], p[1]), int(p[2]))
        p[1] -= 1
        p[2] -= 0.1
    particulas[:] = [p for p in particulas if p[2] > 0]

def desenhar_bloco_gradiente(x, y, tamanho):
    sombra = (50, 50, 50)
    pygame.draw.rect(janela, sombra, (x+5, y+5, tamanho, tamanho), border_radius=20)
    for i in range(tamanho):
        cor = (roxo_escuro[0] + (255 - roxo_escuro[0]) * i // tamanho,
               roxo_escuro[1] + (182 - roxo_escuro[1]) * i // tamanho,
               roxo_escuro[2] + (193 - roxo_escuro[2]) * i // tamanho)
        pygame.draw.line(janela, cor, (x, y+i), (x+tamanho, y+i))

def desenhar_titulo(texto, y):
    titulo = fonte_titulo.render(texto, True, branco)
    janela.blit(titulo, (largura//2 - titulo.get_width()//2, y))

def tela_inicial():
    janela.blit(fundo_img, (0, 0))
    desenhar_titulo("Jogo da Velha", altura//4)
    botao_x, botao_y = largura//2 - 150, altura - 180
    pygame.draw.rect(janela, roxo_escuro, (botao_x, botao_y, 300, 80), border_radius=20)
    texto_botao = fonte.render("Jogar", True, branco)
    janela.blit(texto_botao, (largura//2 - texto_botao.get_width()//2, botao_y + 40 - texto_botao.get_height()//2))

def tela_dificuldade():
    janela.blit(fundo_img, (0, 0))
    desenhar_titulo("Escolha a Dificuldade", altura//6)
    opcoes = ["Fácil", "Médio", "Difícil"]
    for i, opcao in enumerate(opcoes):
        botao_x, botao_y = largura//2 - 150, altura//2 - 100 + i*120
        pygame.draw.rect(janela, roxo_escuro, (botao_x, botao_y, 300, 80), border_radius=20)
        texto_botao = fonte.render(opcao, True, branco)
        janela.blit(texto_botao, (largura//2 - texto_botao.get_width()//2, botao_y + 40 - texto_botao.get_height()//2))

def desenhar_tabuleiro():
    janela.blit(fundo_img, (0, 0))
    desenhar_titulo("Jogo da Velha", 40)
    tamanho = min(largura//5, altura//6)
    margem_x, margem_y = (largura - tamanho*3)//2, (altura - tamanho*3)//2

    # Desenha blocos e marcas
    for i in range(9):
        x, y = margem_x + (i%3)*tamanho, margem_y + (i//3)*tamanho
        desenhar_bloco_gradiente(x, y, tamanho)
        if tabuleiro[i]:
            texto = fonte.render(tabuleiro[i], True, branco)
            janela.blit(texto, (x + tamanho//2 - texto.get_width()//2, y + tamanho//2 - texto.get_height()//2))

    # Linhas do tabuleiro
    for i in range(1, 3):
        pygame.draw.line(janela, roxo_escuro, (margem_x, margem_y + i*tamanho), (margem_x + tamanho*3, margem_y + i*tamanho), 8)
        pygame.draw.line(janela, roxo_escuro, (margem_x + i*tamanho, margem_y), (margem_x + i*tamanho, margem_y + tamanho*3), 8)

    # Placar e mensagem
    placar = fonte_marca.render(f"Jogador: {placar_jogador} | IA: {placar_ia}", True, branco)
    janela.blit(placar, (largura//2 - placar.get_width()//2, 20))
    if mensagem_vencedor:
        msg = fonte.render(mensagem_vencedor, True, branco)
        janela.blit(msg, (largura//2 - msg.get_width()//2, altura - 100))

    desenhar_particulas()

def verificar_vitoria():
    for c in [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]]:
        if tabuleiro[c[0]] == tabuleiro[c[1]] == tabuleiro[c[2]] != "":
            return True
    return False

def reiniciar():
    global tabuleiro, jogador_atual, particulas, mensagem_vencedor
    tabuleiro = ["" for _ in range(9)]
    jogador_atual = "X"
    particulas = []
    mensagem_vencedor = ""

def jogada_ia():
    posicoes = [i for i in range(9) if tabuleiro[i] == ""]
    if dificuldade == "Fácil":
        if posicoes: tabuleiro[random.choice(posicoes)] = "O"
    elif dificuldade == "Médio":
        for i in posicoes:
            tabuleiro[i] = "X"
            if verificar_vitoria(): tabuleiro[i] = "O"; return
            tabuleiro[i] = ""
        if posicoes: tabuleiro[random.choice(posicoes)] = "O"
    else:
        for i in posicoes:
            tabuleiro[i] = "O"
            if verificar_vitoria(): return
            tabuleiro[i] = ""
        for i in posicoes:
            tabuleiro[i] = "X"
            if verificar_vitoria(): tabuleiro[i] = "O"; return
            tabuleiro[i] = ""
        if posicoes: tabuleiro[random.choice(posicoes)] = "O"

def animar_vitoria(duracao):
    tempo = pygame.time.get_ticks()
    while pygame.time.get_ticks() - tempo < duracao:
        janela.blit(fundo_img, (0, 0))
        desenhar_tabuleiro()
        desenhar_particulas()
        pygame.display.flip()
        pygame.time.delay(30)

# Loop principal
tempo = pygame.time.Clock()
rodando = True
while rodando:
    if estado == "menu": tela_inicial()
    elif estado == "dificuldade": tela_dificuldade()
    else: desenhar_tabuleiro()
    pygame.display.flip()

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT: pygame.quit(); sys.exit()
        if evento.type == pygame.VIDEORESIZE:
            largura, altura = evento.size
            janela = pygame.display.set_mode((largura, altura), pygame.RESIZABLE)
            fundo_img = pygame.transform.scale(fundo_img_original, (largura, altura))
        if evento.type == pygame.MOUSEBUTTONDOWN:
            x, y = evento.pos
            if estado == "menu":
                if largura//2-150 <= x <= largura//2+150 and altura-180 <= y <= altura-100: estado = "dificuldade"
            elif estado == "dificuldade":
                for i, opcao in enumerate(["Fácil","Médio","Difícil"]):
                    bx, by = largura//2-150, altura//2-100+i*120
                    if bx <= x <= bx+300 and by <= y <= by+80: dificuldade = opcao; estado = "jogo"
            else:
                tamanho = min(largura//5, altura//6)
                mx, my = (largura - tamanho*3)//2, (altura - tamanho*3)//2
                if mx <= x <= mx+tamanho*3 and my <= y <= my+tamanho*3:
                    col, lin = (x-mx)//tamanho, (y-my)//tamanho
                    idx = lin*3+col
                    if tabuleiro[idx] == "":
                        tabuleiro[idx] = jogador_atual
                        som_click.play()
                        if verificar_vitoria():
                            som_vitoria.play()
                            placar_jogador += 1
                            for _ in range(50): particulas.append([random.randint(mx,mx+tamanho*3),random.randint(my,my+tamanho*3),random.randint(5,10)])
                            animar_vitoria(1500)
                            if placar_jogador == 5:
                                mensagem_vencedor = "Parabéns! Você venceu 5 vezes!"
                                for _ in range(200): particulas.append([random.randint(0,largura),random.randint(0,altura),random.randint(10,20)])
                                animar_vitoria(3000)
                                placar_jogador = placar_ia = 0; estado = "dificuldade"
                            reiniciar()
                        elif "" not in tabuleiro: mensagem_vencedor="Empate!"; pygame.time.wait(1500); reiniciar()
                        else:
                            jogador_atual="O"; jogada_ia()
                            if verificar_vitoria():
                                som_vitoria.play()
                                placar_ia += 1
                                for _ in range(50): particulas.append([random.randint(mx,mx+tamanho*3),random.randint(my,my+tamanho*3),random.randint(5,10)])
                                animar_vitoria(1500)
                                if placar_ia == 5:
                                    mensagem_vencedor = "IA venceu 5 vezes!"
                                    for _ in range(200): particulas.append([random.randint(0,largura),random.randint(0,altura),random.randint(10,20)])
                                    animar_vitoria(3000)
                                    placar_jogador = placar_ia = 0; estado = "dificuldade"
                                reiniciar()
                            elif "" not in tabuleiro: mensagem_vencedor="Empate!"; pygame.time.wait(1500); reiniciar()
                            else: jogador_atual="X"
    tempo.tick(30)