import os
import sys
import time
from pynput import mouse, keyboard

# Lista de ações hardcodadas fornecidas pelo usuário para o Setup "Infernal"
# Ajustado para delay de 0.05s para todas as ações conforme solicitação
ACTIONS = [
    # ==========================================
    # 1. SETUP DO ALQUIMISTA (Alchemist 4-2-0)
    # ==========================================
    # Seleciona o Alquimista com a tecla de atalho 'f'
    {"type": "key_press", "key": "f", "is_special": False, "delay": 0.05, "desc": "Pressionar tecla 'f' (Hotkey do Alquimista)"},
    {"type": "key_release", "key": "f", "is_special": False, "delay": 0.05, "desc": "Soltar tecla 'f'"},
    
    # Clica no mapa para posicionar o Alquimista nas coordenadas (2083, 649)
    {"type": "mouse_click", "x": 2083, "y": 649, "button": "left", "pressed": True, "delay": 0.05, "desc": "Clique para posicionar Alquimista"},
    {"type": "mouse_click", "x": 2083, "y": 649, "button": "left", "pressed": False, "delay": 0.05, "desc": "Soltar clique do Alquimista"},
    
    # Clica novamente no Alquimista para abrir o menu de upgrades
    {"type": "mouse_click", "x": 2083, "y": 649, "button": "left", "pressed": True, "delay": 0.05, "desc": "Selecionar Alquimista para upgrades"},
    {"type": "mouse_click", "x": 2083, "y": 649, "button": "left", "pressed": False, "delay": 0.05, "desc": "Soltar seleção do Alquimista"},
    
    # Upgrades do Caminho Superior (Top Path 1/4) usando a tecla ','
    {"type": "key_press", "key": ",", "is_special": False, "delay": 0.05, "desc": "Upgrade Caminho Superior (1)"},
    {"type": "key_release", "key": ",", "is_special": False, "delay": 0.05, "desc": "Soltar tecla ','"},
    
    # Upgrade Caminho Superior (2/4)
    {"type": "key_press", "key": ",", "is_special": False, "delay": 0.05, "desc": "Upgrade Caminho Superior (2)"},
    {"type": "key_release", "key": ",", "is_special": False, "delay": 0.05, "desc": "Soltar tecla ','"},
    
    # Upgrade Caminho Superior (3/4)
    {"type": "key_press", "key": ",", "is_special": False, "delay": 0.05, "desc": "Upgrade Caminho Superior (3)"},
    {"type": "key_release", "key": ",", "is_special": False, "delay": 0.05, "desc": "Soltar tecla ','"},
    
    # Upgrade Caminho Superior (4/4) -> Alquimista 4-x-x
    {"type": "key_press", "key": ",", "is_special": False, "delay": 0.05, "desc": "Upgrade Caminho Superior (4)"},
    {"type": "key_release", "key": ",", "is_special": False, "delay": 0.05, "desc": "Soltar tecla ','"},
    
    # Upgrades do Caminho do Meio (Middle Path 1/2) usando a tecla '.'
    {"type": "key_press", "key": ".", "is_special": False, "delay": 0.05, "desc": "Upgrade Caminho do Meio (1)"},
    {"type": "key_release", "key": ".", "is_special": False, "delay": 0.05, "desc": "Soltar tecla '.'"},
    
    # Upgrade Caminho do Meio (2/2) -> Alquimista 4-2-0 completo!
    {"type": "key_press", "key": ".", "is_special": False, "delay": 0.05, "desc": "Upgrade Caminho do Meio (2)"},
    {"type": "key_release", "key": ".", "is_special": False, "delay": 0.05, "desc": "Soltar tecla '.'"},
    
    # Pressiona 'z' (Hotkey do Sniper) para se preparar para o próximo macaco
    {"type": "key_press", "key": "z", "is_special": False, "delay": 0.05, "desc": "Pressionar tecla 'z' (Hotkey do Sniper)"},
    {"type": "key_release", "key": "z", "is_special": False, "delay": 0.05, "desc": "Soltar tecla 'z'"},

    # ==========================================
    # 2. SETUP DO SNIPER 1 (Sniper 2-3-0)
    # ==========================================
    # Clica no mapa para posicionar o primeiro Sniper nas coordenadas (2079, 748)
    {"type": "mouse_click", "x": 2079, "y": 748, "button": "left", "pressed": True, "delay": 0.05, "desc": "Clique para posicionar Sniper 1"},
    {"type": "mouse_click", "x": 2079, "y": 748, "button": "left", "pressed": False, "delay": 0.05, "desc": "Soltar clique do Sniper 1"},
    
    # Clica novamente para abrir o menu do Sniper 1
    {"type": "mouse_click", "x": 2079, "y": 748, "button": "left", "pressed": True, "delay": 0.05, "desc": "Selecionar Sniper 1 para upgrades"},
    {"type": "mouse_click", "x": 2079, "y": 748, "button": "left", "pressed": False, "delay": 0.05, "desc": "Soltar seleção do Sniper 1"},
    
    # Upgrades do Caminho Superior (Top Path 1/2) usando ','
    {"type": "key_press", "key": ",", "is_special": False, "delay": 0.05, "desc": "Upgrade Sniper 1 Caminho Superior (1)"},
    {"type": "key_release", "key": ",", "is_special": False, "delay": 0.05, "desc": "Soltar tecla ','"},
    
    # Upgrade Caminho Superior (2/2)
    {"type": "key_press", "key": ",", "is_special": False, "delay": 0.05, "desc": "Upgrade Sniper 1 Caminho Superior (2)"},
    {"type": "key_release", "key": ",", "is_special": False, "delay": 0.05, "desc": "Soltar tecla ','"},
    
    # Upgrades do Caminho do Meio (Middle Path 1/3) usando '.'
    {"type": "key_press", "key": ".", "is_special": False, "delay": 0.05, "desc": "Upgrade Sniper 1 Caminho do Meio (1)"},
    {"type": "key_release", "key": ".", "is_special": False, "delay": 0.05, "desc": "Soltar tecla '.'"},
    
    # Upgrade Caminho do Meio (2/3)
    {"type": "key_press", "key": ".", "is_special": False, "delay": 0.05, "desc": "Upgrade Sniper 1 Caminho do Meio (2)"},
    {"type": "key_release", "key": ".", "is_special": False, "delay": 0.05, "desc": "Soltar tecla '.'"},
    
    # Upgrade Caminho do Meio (3/3) -> Sniper 2-3-0 completo!
    {"type": "key_press", "key": ".", "is_special": False, "delay": 0.05, "desc": "Upgrade Sniper 1 Caminho do Meio (3)"},
    {"type": "key_release", "key": ".", "is_special": False, "delay": 0.05, "desc": "Soltar tecla '.'"},
    
    # Pressiona 'z' novamente para selecionar o segundo Sniper
    {"type": "key_press", "key": "z", "is_special": False, "delay": 0.05, "desc": "Pressionar tecla 'z' (Hotkey do Sniper 2)"},
    {"type": "key_release", "key": "z", "is_special": False, "delay": 0.05, "desc": "Soltar tecla 'z'"},

    # ==========================================
    # 3. SETUP DO SNIPER 2 (Sniper 0-2-4)
    # ==========================================
    # Clica para posicionar o segundo Sniper nas coordenadas (2113, 850)
    {"type": "mouse_click", "x": 2113, "y": 850, "button": "left", "pressed": True, "delay": 0.05, "desc": "Clique para posicionar Sniper 2"},
    {"type": "mouse_click", "x": 2113, "y": 850, "button": "left", "pressed": False, "delay": 0.05, "desc": "Soltar clique do Sniper 2"},
    
    # Clica no Sniper 2 para selecioná-lo para os upgrades
    {"type": "mouse_click", "x": 2113, "y": 850, "button": "left", "pressed": True, "delay": 0.05, "desc": "Selecionar Sniper 2 para upgrades"},
    {"type": "mouse_click", "x": 2113, "y": 850, "button": "left", "pressed": False, "delay": 0.05, "desc": "Soltar seleção do Sniper 2"},
    
    # Upgrades do Caminho Inferior (Bottom Path 1/4) usando a tecla ';'
    {"type": "key_press", "key": ";", "is_special": False, "delay": 0.05, "desc": "Upgrade Sniper 2 Caminho Inferior (1)"},
    {"type": "key_release", "key": ";", "is_special": False, "delay": 0.05, "desc": "Soltar tecla ';'"},
    
    # Upgrade Caminho Inferior (2/4)
    {"type": "key_press", "key": ";", "is_special": False, "delay": 0.05, "desc": "Upgrade Sniper 2 Caminho Inferior (2)"},
    {"type": "key_release", "key": ";", "is_special": False, "delay": 0.05, "desc": "Soltar tecla ';'"},
    
    # Upgrade Caminho Inferior (3/4)
    {"type": "key_press", "key": ";", "is_special": False, "delay": 0.05, "desc": "Upgrade Sniper 2 Caminho Inferior (3)"},
    {"type": "key_release", "key": ";", "is_special": False, "delay": 0.05, "desc": "Soltar tecla ';'"},
    
    # Upgrade Caminho Inferior (4/4) -> Sniper x-x-4
    {"type": "key_press", "key": ";", "is_special": False, "delay": 0.05, "desc": "Upgrade Sniper 2 Caminho Inferior (4)"},
    {"type": "key_release", "key": ";", "is_special": False, "delay": 0.05, "desc": "Soltar tecla ';'"},
    
    # Upgrades do Caminho do Meio (Middle Path 1/2) usando '.'
    {"type": "key_press", "key": ".", "is_special": False, "delay": 0.05, "desc": "Upgrade Sniper 2 Caminho do Meio (1)"},
    {"type": "key_release", "key": ".", "is_special": False, "delay": 0.05, "desc": "Soltar tecla '.'"},
    
    # Upgrade Caminho do Meio (2/2) -> Sniper 0-2-4 completo!
    {"type": "key_press", "key": ".", "is_special": False, "delay": 0.05, "desc": "Upgrade Sniper 2 Caminho do Meio (2)"},
    {"type": "key_release", "key": ".", "is_special": False, "delay": 0.05, "desc": "Soltar tecla '.'"},

    # ==========================================
    # 4. SETUP DO HERÓI (Hero) E INÍCIO DE RODADA
    # ==========================================
    # Clique para selecionar o Herói no menu/painel de compra
    {"type": "mouse_click", "x": 2280, "y": 295, "button": "left", "pressed": True, "delay": 0.05, "desc": "Clique para selecionar Herói no painel"},
    {"type": "mouse_click", "x": 2280, "y": 295, "button": "left", "pressed": False, "delay": 0.05, "desc": "Soltar seleção do Herói"},
    
    # Clique no mapa para posicionar o Herói na coordenada (1119, 428)
    {"type": "mouse_click", "x": 1119, "y": 428, "button": "left", "pressed": True, "delay": 0.05, "desc": "Clique para posicionar o Herói no mapa"},
    {"type": "mouse_click", "x": 1119, "y": 428, "button": "left", "pressed": False, "delay": 0.05, "desc": "Soltar clique de posicionamento do Herói"},
    
    # Duplo clique no botão de iniciar rodada / acelerar jogo (Fast Forward) em (2466, 1370)
    {"type": "mouse_click", "x": 2466, "y": 1370, "button": "left", "pressed": True, "delay": 0.05, "desc": "Primeiro clique no botão Play (Iniciar Rodada)"},
    {"type": "mouse_click", "x": 2466, "y": 1370, "button": "left", "pressed": False, "delay": 0.05, "desc": "Soltar botão Play"},
    {"type": "mouse_click", "x": 2466, "y": 1370, "button": "left", "pressed": True, "delay": 0.05, "desc": "Segundo clique no botão Play (Acelerar Jogo)"},
    {"type": "mouse_click", "x": 2466, "y": 1370, "button": "left", "pressed": False, "delay": 0.05, "desc": "Soltar botão Play acelerado"},
    
    # Clique final de confirmação / finalização de menu na coordenada (-775, 1310)
    {"type": "mouse_click", "x": -775, "y": 1310, "button": "left", "pressed": True, "delay": 0.05, "desc": "Clique final (outra janela/confirmação)"},
    {"type": "mouse_click", "x": -775, "y": 1310, "button": "left", "pressed": False, "delay": 0.05, "desc": "Soltar clique final"}
]

def deserialize_key(key_str):
    """Retorna o objeto KeyCode correspondente à string fornecida."""
    return keyboard.KeyCode.from_char(key_str)

def play_setup():
    """Reproduz a sequência de ações com segurança e mensagens informativas."""
    print("\n" + "="*60)
    print(" INICIANDO AUTOPLAY INFERNAL (SETUP ULTRA RÁPIDO) ".center(60, "="))
    print("="*60)
    print(f"-> {len(ACTIONS)} ações mapeadas com delay constante de 0.05s.")
    print("-> RECURSO DE SEGURANÇA: Mova o mouse para o CANTO SUPERIOR ESQUERDO")
    print("   da sua tela (coordenada 0,0) a qualquer momento para abortar!")
    print("="*60)
    
    # Contagem regressiva para dar tempo de focar no jogo
    for i in range(5, 0, -1):
        print(f"Foque na janela do jogo! Começando em {i}...")
        time.sleep(1)
        
    mouse_controller = mouse.Controller()
    keyboard_controller = keyboard.Controller()
    
    print("\nExecutando setup ultra rápido...")
    
    for idx, action in enumerate(ACTIONS, start=1):
        # Fail-safe ativo: Se o usuário mover manualmente o mouse para o canto superior esquerdo (0, 0)
        current_pos = mouse_controller.position
        if current_pos[0] <= 5 and current_pos[1] <= 5:
            print("\n[FAIL-SAFE ATIVADO] Reprodução cancelada imediatamente pelo usuário!")
            sys.exit(0)
            
        # Espera o delay da ação (forçado a 0.05s)
        delay = action.get("delay", 0.05)
        if delay > 0:
            time.sleep(delay)
            
        action_type = action["type"]
        description = action.get("desc", "Ação Genérica")
        
        print(f"[{idx}/{len(ACTIONS)}] {description}...", end="\r", flush=True)
        
        try:
            if action_type == "mouse_click":
                x = action["x"]
                y = action["y"]
                button = mouse.Button[action["button"]]
                pressed = action["pressed"]
                
                mouse_controller.position = (x, y)
                if pressed:
                    mouse_controller.press(button)
                else:
                    mouse_controller.release(button)
                    
            elif action_type in ("key_press", "key_release"):
                key = deserialize_key(action["key"])
                
                if action_type == "key_press":
                    keyboard_controller.press(key)
                else:
                    keyboard_controller.release(key)
        except Exception as e:
            print(f"\n[Aviso] Falha ao executar ação #{idx} ({description}): {e}")
            
    print("\n\n[SUCESSO] Setup 'Infernal' ultra rápido concluído! Bom jogo.")

if __name__ == "__main__":
    try:
        play_setup()
    except KeyboardInterrupt:
        print("\n\n[INFO] Script abortado manualmente.")
