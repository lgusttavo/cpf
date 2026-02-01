import logging
import azure.functions as func
import json
import re

app = func.FunctionApp()

@app.route(route="validate_cpf", auth_level=func.AuthLevel.ANONYMOUS)
def validate_cpf(req: func.HttpRequest) -> func.HttpResponse:
    """
    Função de entrada para validação de CPF.
    Esta função aceita requisições HTTP e valida se o CPF fornecido é matematicamente válido.
    
    Args:
        req (func.HttpRequest): O objeto de requisição HTTP.

    Returns:
        func.HttpResponse: A resposta HTTP contendo o resultado da validação em formato JSON.
    """
    logging.info('Processando requisição de validação de CPF.')

    # Tenta obter o CPF da query string ou do corpo da requisição
    cpf_input = req.params.get('cpf')
    if not cpf_input:
        try:
            req_body = req.get_json()
        except ValueError:
            pass
        else:
            cpf_input = req_body.get('cpf')

    if cpf_input:
        # Inicio do bloco de processamento da validação
        logging.info(f"CPF recebido para validação: {cpf_input}")
        
        # Passo 1: Limpeza dos dados
        # Remove caracteres não numéricos para garantir que apenas números sejam processados
        clean_cpf = re.sub(r'\D', '', cpf_input)
        
        # Verifica se o CPF tem 11 dígitos, que é o tamanho padrão para um CPF
        if len(clean_cpf) != 11:
            return func.HttpResponse(
                json.dumps({"valid": False, "message": "O CPF deve conter exatamente 11 dígitos."}),
                mimetype="application/json",
                status_code=400
            )
            
        # Verifica se todos os dígitos são iguais (ex: 111.111.111-11), o que é inválido apesar de passar no cálculo
        if clean_cpf == clean_cpf[0] * len(clean_cpf):
             return func.HttpResponse(
                json.dumps({"valid": False, "message": "CPFs com todos os dígitos iguais são inválidos."}),
                mimetype="application/json",
                status_code=200
            )

        # Passo 2: Cálculo do primeiro dígito verificador
        # O CPF é composto por 9 digitos + 2 verificadores. 
        # Vamos calcular o primeiro verificador usando os 9 primeiros digitos.
        sum_of_products = 0
        weight = 10
        
        for digit in clean_cpf[:9]:
            sum_of_products += int(digit) * weight
            weight -= 1
            
        # O resto da divisão da soma por 11 define o dígito
        remainder = sum_of_products % 11
        
        if remainder < 2:
            first_verifier_digit = 0
        else:
            first_verifier_digit = 11 - remainder
            
        # Passo 3: Verificação do primeiro dígito
        if int(clean_cpf[9]) != first_verifier_digit:
            return func.HttpResponse(
                json.dumps({"valid": False, "message": "Primeiro dígito verificador inválido."}),
                 mimetype="application/json",
                 status_code=200
            )
            
        # Passo 4: Cálculo do segundo dígito verificador
        # Agora usamos os 9 digitos originais + o primeiro verificador calculado/confirmado
        sum_of_products_2 = 0
        weight_2 = 11
        
        for digit in clean_cpf[:10]:
            sum_of_products_2 += int(digit) * weight_2
            weight_2 -= 1
            
        remainder_2 = sum_of_products_2 % 11
        
        if remainder_2 < 2:
            second_verifier_digit = 0
        else:
            second_verifier_digit = 11 - remainder_2
            
        # Passo 5: Verificação do segundo dígito
        if int(clean_cpf[10]) != second_verifier_digit:
             return func.HttpResponse(
                json.dumps({"valid": False, "message": "Segundo dígito verificador inválido."}),
                 mimetype="application/json",
                 status_code=200
            )
            
        # Se chegou até aqui, o CPF é válido matematicamente
        message = "O CPF informado é válido."
        logging.info("Validação concluída com sucesso.")
        
        return func.HttpResponse(
             json.dumps({"valid": True, "message": message, "formatted": f"{clean_cpf[:3]}.{clean_cpf[3:6]}.{clean_cpf[6:9]}-{clean_cpf[9:]}"}),
             mimetype="application/json",
             status_code=200
        )

    else:
        return func.HttpResponse(
             "Por favor, informe um CPF na query string ou no corpo da requisição (JSON) para validação.",
             status_code=400
        )
