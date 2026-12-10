import csv
import unicodedata
from datetime import date
from pathlib import Path

from app.services.csv_service import (
    ler_csv,
    adicionar_linha,
    escrever_csv,
    gerar_id
)


PASTA_PROJETO = Path(__file__).resolve().parents[2]
ARQUIVO_OBJETOS = str(PASTA_PROJETO / 'data' / 'objetos.csv')

COLUNAS_OBJETOS = [
    'id', 'nome', 'imagem', 'local',
    'categoria', 'data', 'cadastrado_por', 'contato'
]

CATEGORIAS = [
    'documentos', 'eletronicos', 'roupas',
    'material', 'chaves', 'outros'
]


def validar_nome(nome):
    nome = nome.strip()
    return 3 <= len(nome) <= 50


def validar_local(local):
    local = local.strip()
    return 3 <= len(local) <= 60


def validar_categoria(categoria):
    return categoria in CATEGORIAS


def validar_data(data):
    try:
        data_objeto = date.fromisoformat(data)
    except ValueError:
        return False

    return data_objeto <= date.today()

def validar_contato(contato):
    contato = contato.strip()

    return (
        '@' in contato
        and '.' in contato.split('@')[-1]
        and ' ' not in contato
    )

def listar_objetos():
    garantir_coluna_cadastrado_por()
    return ler_csv(ARQUIVO_OBJETOS)


def garantir_coluna_cadastrado_por():
    if not Path(ARQUIVO_OBJETOS).exists():
        return

    with open(ARQUIVO_OBJETOS, 'r', newline='', encoding='utf-8') as arquivo_csv:
        leitor = csv.DictReader(arquivo_csv)
        colunas = leitor.fieldnames or []
        objetos = list(leitor)

    if 'cadastrado_por' in colunas and 'contato' in colunas:
        return

    for objeto in objetos:
        objeto.setdefault('cadastrado_por', '')
        objeto.setdefault('contato', '')
    escrever_csv(ARQUIVO_OBJETOS, COLUNAS_OBJETOS, objetos)



def criar_objeto(nome, imagem, local, categoria, data, cadastrado_por, contato):
    if not validar_nome(nome):
        return False, 'O nome deve ter entre 3 e 50 caracteres.'
    elif not validar_local(local):
        return False, 'O local deve ter entre 3 e 60 caracteres.'
    elif not validar_categoria(categoria):
        return False, 'Escolha uma categoria válida.'
    elif not validar_data(data):
        return False, 'Informe uma data válida, que não seja no futuro.'
    elif not validar_contato(contato):
        return False, 'Informe um e-mail de contato válido.'

    cadastrado_por = (cadastrado_por or '').strip().casefold()
    if not cadastrado_por:
        return False, 'Não foi possível identificar o usuário cadastrante.'

    garantir_coluna_cadastrado_por()

    novo_objeto = {
        'id': gerar_id(ARQUIVO_OBJETOS),
        'nome': nome.strip(),
        'imagem': imagem,
        'local': local.strip(),
        'categoria': categoria,
        'data': data,
        'cadastrado_por': cadastrado_por,
        'contato': contato
    }

    adicionar_linha(
        ARQUIVO_OBJETOS,
        COLUNAS_OBJETOS,
        novo_objeto
    )

    return True, novo_objeto


def listar_objeto_id(id):
    objetos = listar_objetos()

    for objeto in objetos:
        if objeto['id'] == str(id):
            return objeto


def listar_objetos_usuario(email):
    email = (email or '').strip().casefold()
    if not email:
        return []

    return [
        objeto for objeto in listar_objetos()
        if objeto.get('cadastrado_por', '').strip().casefold() == email
    ]


def listar_objeto_usuario(id, email):
    email = (email or '').strip().casefold()
    for objeto in listar_objetos_usuario(email):
        if objeto['id'] == str(id):
            return objeto


def atualizar_objeto(id, email, nome, imagem, local, categoria, data, contato):
    if not validar_nome(nome):
        return False, 'O nome deve ter entre 3 e 50 caracteres.'
    elif not validar_local(local):
        return False, 'O local deve ter entre 3 e 60 caracteres.'
    elif not validar_categoria(categoria):
        return False, 'Escolha uma categoria válida.'
    elif not validar_data(data):
        return False, 'Informe uma data válida, que não seja no futuro.'
    elif not validar_contato(contato):
        return False, 'Informe um e-mail de contato válido.'

    email = (email or '').strip().casefold()
    if not email:
        return False, None

    objetos = listar_objetos()
    for indice, item in enumerate(objetos):
        if (
            item['id'] == str(id)
            and item.get('cadastrado_por', '').strip().casefold() == email
        ):
            item.update({
                'nome': nome.strip(),
                'imagem': imagem,
                'local': local.strip(),
                'categoria': categoria,
                'data': data,
                'contato': contato
            })
            objetos[indice] = item
            escrever_csv(ARQUIVO_OBJETOS, COLUNAS_OBJETOS, objetos)
            return True, item

    return False, None


def excluir_objeto(id, email):
    email = (email or '').strip().casefold()
    if not email:
        return False

    objetos = listar_objetos()
    restantes = [
        objeto for objeto in objetos
        if not (
            objeto['id'] == str(id)
            and objeto.get('cadastrado_por', '').strip().casefold() == email
        )
    ]

    if len(restantes) == len(objetos):
        return False

    escrever_csv(ARQUIVO_OBJETOS, COLUNAS_OBJETOS, restantes)
    return True


def normalizar_texto_busca(texto):
    texto = texto.strip().casefold()
    texto_decomposto = unicodedata.normalize('NFD', texto)

    return ''.join(
        simbolo for simbolo in texto_decomposto
        if unicodedata.category(simbolo) != 'Mn'
    )


def filtrar_objetos_por_nome(objetos, texto_busca):
    texto_normalizado = normalizar_texto_busca(texto_busca)

    if texto_normalizado == '':
        return objetos

    objetos_encontrados = []

    for objeto_item in objetos:
        nome_normalizado = normalizar_texto_busca(
            objeto_item.get('nome', '')
        )

        if texto_normalizado in nome_normalizado:
            objetos_encontrados.append(objeto_item)

    return objetos_encontrados

def filtrar_objetos_por_categoria(objetos, categoria_filtro):
    if categoria_filtro == '':
        return objetos

    objetos_encontrados = []

    for objeto_item in objetos:
        if objeto_item.get('categoria', '') == categoria_filtro:
            objetos_encontrados.append(objeto_item)

    return objetos_encontrados

def filtrar_objetos_por_data(objetos, data_filtro):
    if data_filtro == '':
        return objetos

    try:
        date.fromisoformat(data_filtro)
    except ValueError:
        return objetos

    objetos_encontrados = []

    for objeto_item in objetos:
        if objeto_item.get('data', '') == data_filtro:
            objetos_encontrados.append(objeto_item)

    return objetos_encontrados
