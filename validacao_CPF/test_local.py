import requests
import json

def test_cpf_validation(cpf):
    """
    Testa a validação de um CPF enviando uma requisição para o endpoint local.
    Certifique-se de que a Azure Function esteja rodando localmente (func start).
    """
    url = "http://localhost:7071/api/validate_cpf"
    
    # Payload com o CPF a ser testado
    payload = {"cpf": cpf}
    
    try:
        # Envia requisição POST
        response = requests.post(url, json=payload)
        
        # Verifica o status da resposta
        if response.status_code == 200:
            data = response.json()
            print(f"CPF: {cpf} | Válido: {data.get('valid')} | Mensagem: {data.get('message')}")
        else:
            print(f"Erro ao validar CPF {cpf}. Status: {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("Erro de conexão. Certifique-se de que a Azure Function está rodando (comando 'func start').")

if __name__ == "__main__":
    print("--- Iniciando bateria de testes de CPF ---")
    
    # Lista de CPFs para teste (alguns gerados aleatoriamente para exemplo)
    cpfs_to_test = [
        "123.456.789-00", # Inválido
        "111.111.111-11", # Inválido (digitos iguais)
        "52998224725"     # Válido (exemplo)
    ]
    
    for cpf in cpfs_to_test:
        test_cpf_validation(cpf)
