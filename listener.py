import os
import sys
import time
import json
from pynput import mouse, keyboard

# Nome do arquivo onde as ações gravadas serão salvas
ACTIONS_FILE = "actions.json"

# Lista global para armazenar as ações gravadas e o controle de tempo
actions = []
last_time = time.time()

def serialize_key(key):
    """Converte um objeto Key do pynput em um formato serializável em JSON."""
    if isinstance(key, keyboard.Key):
        return {"key": key.name, "is_special": True}
    elif isinstance(key, keyboard.KeyCode):
        if key.char is not None:
            return {"key": key.char, "is_special": False}
        else:
            return {"key": key.vk, "is_special": False, "is_vk": True}
    else:
        return {"key": str(key), "is_special": True}

def deserialize_key(key_str, is_special, is_vk=False):
    """Reconverte strings do JSON em objetos Key correspondentes do pynput."""
    if is_special:
        try:
            return keyboard.Key[key_str]
        except KeyError:
            return key_str
    elif is_vk:
        return keyboard.KeyCode.from_vk(int(key_str))
    else:
        return keyboard.KeyCode.from_char(key_str)

# --- CALL_BACKS DO LISTENER ---

def record_event(event_data):
    """Registra um evento com o cálculo do intervalo de tempo (delay) desde o anterior."""
    global last_time
    current_time = time.time()
    delay = current_time - last_time
    last_time = current_time
    
    event_data["delay"] = delay
    actions.append(event_data)

def on_click(x, y, button, pressed):
    """Callback disparado em cliques do mouse."""
    record_event({
        "type": "mouse_click",
        "x": x,
        "y": y,
        "button": button.name,
        "pressed": pressed
    })

def on_scroll(x, y, dx, dy):
    """Callback disparado ao rolar a roda do mouse (scroll)."""
    record_event({
        "type": "mouse_scroll",
        "x": x,
        "y": y,
        "dx": dx,
        "dy": dy
    })

def on_press(key):
    """Callback disparado quando uma tecla é pressionada."""
    key_data = serialize_key(key)
    record_event({
        "type": "key_press",
        "key": key_data["key"],
        "is_special": key_data["is_special"],
        "is_vk": key_data.get("is_vk", False)
    })

def on_release(key):
    """Callback disparado quando uma tecla é liberada."""
    key_data = serialize_key(key)
    record_event({
        "type": "key_release",
        "key": key_data["key"],
        "is_special": key_data["is_special"],
        "is_vk": key_data.get("is_vk", False)
    })

# --- LIMPEZA DOS EVENTOS ---

def clean_trailing_ctrl_c(actions_list):
    """Remove os eventos finais referentes ao comando de parada Ctrl+C."""
    # Percorre o final da lista removendo teclas de controle (ctrl) e a tecla 'c'
    while actions_list:
        last = actions_list[-1]
        if last["type"] in ("key_press", "key_release"):
            key = last["key"]
            if key in ("ctrl", "ctrl_l", "ctrl_r", "c", "\x03"):
                actions_list.pop()
                continue
        break

# --- MODOS DE OPERAÇÃO ---

def record_actions():
    """Inicia os listeners para gravar as ações do usuário até receber Ctrl+C."""
    global actions, last_time
    actions = []
    
    print("\n" + "="*50)
    print(" INICIANDO GRAVAÇÃO ".center(50, "="))
    print("="*50)
    print("-> Tudo o que você fizer no mouse e teclado será gravado.")
    print("-> Pressione Ctrl+C neste terminal para ENCERRAR a gravação.")
    print("="*50)
    
    # Aguarda 2 segundos para o usuário se preparar
    for i in range(2, 0, -1):
        print(f"Começando em {i}...")
        time.sleep(1)
        
    last_time = time.time()
    
    # Configura e inicia os listeners em threads secundárias
    mouse_listener = mouse.Listener(on_click=on_click, on_scroll=on_scroll)
    keyboard_listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    
    mouse_listener.start()
    keyboard_listener.start()
    
    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\n\n[INFO] Interrupção de teclado capturada. Parando listeners...")
    finally:
        mouse_listener.stop()
        keyboard_listener.stop()
        
    # Limpa o evento 'Ctrl+C' usado para parar para não poluir a reprodução
    clean_trailing_ctrl_c(actions)
    
    # Ajusta o delay da primeira ação para ser imediato ou bem rápido
    if actions:
        actions[0]["delay"] = 0.5
        
    # Salva no arquivo JSON
    with open(ACTIONS_FILE, "w", encoding="utf-8") as f:
        json.dump(actions, f, indent=2)
        
    print(f"\n[SUCESSO] Gravação concluída! {len(actions)} ações salvas em '{ACTIONS_FILE}'.")


def play_actions():
    """Lê o arquivo de ações e as reproduz com exatidão."""
    if not os.path.exists(ACTIONS_FILE):
        print(f"\n[ERRO] O arquivo '{ACTIONS_FILE}' não existe. Por favor, grave uma sequência primeiro.")
        return
        
    with open(ACTIONS_FILE, "r", encoding="utf-8") as f:
        recorded_actions = json.load(f)
        
    if not recorded_actions:
        print("\n[ERRO] O arquivo de gravação está vazio.")
        return
        
    print("\n" + "="*50)
    print(" INICIANDO REPRODUÇÃO ".center(50, "="))
    print("="*50)
    print(f"-> {len(recorded_actions)} ações carregadas.")
    print("-> RECURSO DE SEGURANÇA: Mova o mouse para o CANTO SUPERIOR ESQUERDO")
    print("   da sua tela (coordenada 0,0) a qualquer momento para abortar!")
    print("="*50)
    
    for i in range(3, 0, -1):
        print(f"Iniciando em {i}...")
        time.sleep(1)
        
    mouse_controller = mouse.Controller()
    keyboard_controller = keyboard.Controller()
    
    print("\nReproduzindo... Mantenha a calma e evite mexer no mouse/teclado.")
    
    for idx, action in enumerate(recorded_actions, start=1):
        # Fail-safe: Se o mouse for movido manualmente pelo usuário para a quina superior esquerda
        current_pos = mouse_controller.position
        if current_pos[0] <= 5 and current_pos[1] <= 5:
            print("\n[FAIL-SAFE ACTIVED] Reprodução abortada pelo usuário movendo o mouse para o canto da tela.")
            return
            
        # Respeita o intervalo gravado
        delay = action.get("delay", 0)
        delay = 0.5
        if delay > 0:
            time.sleep(delay)
            
        action_type = action["type"]
        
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
                    
            elif action_type == "mouse_scroll":
                x = action["x"]
                y = action["y"]
                dx = action["dx"]
                dy = action["dy"]
                
                mouse_controller.position = (x, y)
                mouse_controller.scroll(dx, dy)
                
            elif action_type in ("key_press", "key_release"):
                key_str = action["key"]
                is_special = action["is_special"]
                is_vk = action.get("is_vk", False)
                
                key = deserialize_key(key_str, is_special, is_vk)
                
                if action_type == "key_press":
                    keyboard_controller.press(key)
                else:
                    keyboard_controller.release(key)
        except Exception as e:
            print(f"\n[Aviso] Falha ao executar ação #{idx} ({action_type}): {e}")
            
    print("\n[SUCESSO] Reprodução finalizada com sucesso!")


def main():
    """Menu principal interativo."""
    while True:
        print("\n" + "="*40)
        print(" SCRIPT DE AUTOMAÇÃO (RECORD/PLAY) ".center(40, "="))
        print("="*40)
        print("1. Gravar nova sequência de ações")
        print("2. Reproduzir sequência gravada")
        print("3. Sair")
        print("="*40)
        
        try:
            choice = input("Escolha uma opção (1-3): ").strip()
        except KeyboardInterrupt:
            print("\nSaindo...")
            break
            
        if choice == "1":
            record_actions()
        elif choice == "2":
            play_actions()
        elif choice == "3":
            print("\nSaindo. Até mais!")
            break
        else:
            print("\n[Opção Inválida] Por favor, insira 1, 2 ou 3.")

if __name__ == "__main__":
    main()
