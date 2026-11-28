import math

PERCENTUAL_ATRASO = {
    "popular": 1.10,
    "suv": 1.20,
    "esportivo": 1.30,
}

PERCENTUAL_AVARIA = {
    "leve": 0.20,
    "moderado": 0.30,
    "grave": 0.60, 
}

def calcular_multa_atraso(data_prevista, data_efetiva, valor_diaria, categoria):

    if data_efetiva <= data_prevista: 
        return 0

    atraso = data_efetiva - data_prevista
    dias = math.ceil(atraso.total_seconds() / 86400)
    percentual = PERCENTUAL_ATRASO[categoria.lower()]

    return dias * valor_diaria * percentual

def calcular_multa_avaria(grau, valor_seguro):

    percentual = PERCENTUAL_AVARIA[grau.lower()]

    return valor_seguro * percentual