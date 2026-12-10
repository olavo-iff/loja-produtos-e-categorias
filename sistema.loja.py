import mysql.connector
from mysql.connector import Error, IntegrityError, DataError, OperationalError, ProgrammingError

# ==============================================================================
# ETAPA 4 - CONEXÃO ENTRE PYTHON E MYSQL
# ==============================================================================
def conectar():
    """Estabelece e retorna a conexão com o banco de dados MySQL."""
    try:
        conexao = mysql.connector.connect(
            host="localhost",
            user="root",       # Verifique se o seu usuário no MySQL é root
            password="",       # Coloque a senha do seu MySQL aqui, se tiver
            database="loja_db"
        )
        if conexao.is_connected():
            return conexao
    except OperationalError as erro:
        print(f"\n[ERRO OPERACIONAL] Não foi possível conectar ao servidor MySQL: {erro}")
    except ProgrammingError as erro:
        print(f"\n[ERRO DE CONFIGURAÇÃO] Banco de dados inexistente ou credenciais inválidas: {erro}")
    except Error as erro:
        print(f"\n[ERRO MYSQL] Falha inesperada ao conectar: {erro}")
    
    return None

# ==============================================================================
# FUNÇÕES AUXILIARES DE ENTRADA SEGURA (TRATAMENTO DE ValueError)
# ==============================================================================
def ler_inteiro(mensagem):
    """Lê um número inteiro tratando entradas não numéricas."""
    while True:
        try:
            valor = int(input(mensagem).strip())
            return valor
        except ValueError:
            print("Entrada inválida! Por favor, digite apenas números inteiros.")

def ler_decimal(mensagem):
    """Lê um número decimal tratando entradas inválidas."""
    while True:
        try:
            entrada = input(mensagem).strip().replace(",", ".")
            valor = float(entrada)
            return valor
        except ValueError:
            print("Entrada inválida! Digite um valor numérico válido (ex: 49.90).")

# Teste rápido apenas para validar este bloco (apagaremos depois)
# ==============================================================================
# ETAPA 5 - CRUD ENTIDADE 1: CATEGORIAS
# ==============================================================================

def cadastrar_categorias(conexao):
    print("\n--- CADASTRAR NOVA CATEGORIA ---")
    nome = input("Nome da categoria: ").strip()
    if not nome:
        print("O nome da categoria é obrigatório.")
        return

    descricao = input("Descrição (opcional): ").strip()
    descricao = descricao if descricao else None

    cursor = conexao.cursor()
    sql = "INSERT INTO categorias (nome, descricao) VALUES (%s, %s)"
    try:
        cursor.execute(sql, (nome, descricao))
        conexao.commit()
        print(f"Categoria '{nome}' cadastrada com sucesso! (ID: {cursor.lastrowid})")
    except IntegrityError:
        conexao.rollback()
        print(f"Erro de integridade: Já existe uma categoria cadastrada com o nome '{nome}'.")
    except DataError as erro:
        conexao.rollback()
        print(f"Erro nos dados informados (verifique o tamanho do texto): {erro}")
    except ProgrammingError as erro:
        conexao.rollback()
        print(f"Erro de sintaxe ou estrutura SQL: {erro}")
    except Error as erro:
        conexao.rollback()
        print(f"Erro ao cadastrar categoria: {erro}")
    finally:
        cursor.close()


def listar_categorias(conexao):
    print("\n--- LISTA DE CATEGORIAS ---")
    cursor = conexao.cursor()
    sql = "SELECT id_categoria, nome, descricao FROM categorias ORDER BY id_categoria"
    try:
        cursor.execute(sql)
        registros = cursor.fetchall()

        if not registros:
            print("Nenhuma categoria cadastrada.")
            return False

        print(f"{'ID':<5} | {'NOME':<25} | {'DESCRIÇÃO'}")
        print("-" * 70)
        for cat in registros:
            desc = cat[2] if cat[2] else "Sem descrição"
            print(f"{cat[0]:<5} | {cat[1]:<25} | {desc}")
        return True
    except ProgrammingError as erro:
        print(f"Erro na consulta SQL: {erro}")
    except Error as erro:
        print(f"Erro ao listar categorias: {erro}")
    finally:
        cursor.close()
    return False


def consultar_categorias(conexao):
    print("\n--- CONSULTAR CATEGORIA POR ID ---")
    id_cat = ler_inteiro("Informe o ID da categoria: ")

    cursor = conexao.cursor()
    sql = "SELECT id_categoria, nome, descricao FROM categorias WHERE id_categoria = %s"
    try:
        cursor.execute(sql, (id_cat,))
        categoria = cursor.fetchone()

        if categoria:
            print(f"\nID: {categoria[0]}")
            print(f"Nome: {categoria[1]}")
            print(f"Descrição: {categoria[2] if categoria[2] else 'Sem descrição'}")
        else:
            print(f"Nenhuma categoria encontrada com o ID {id_cat}.")
    except Error as erro:
        print(f"Erro ao consultar categoria: {erro}")
    finally:
        cursor.close()


def atualizar_categorias(conexao):
    print("\n--- ATUALIZAR CATEGORIA ---")
    if not listar_categorias(conexao):
        return

    id_cat = ler_inteiro("\nInforme o ID da categoria que deseja atualizar: ")
    cursor = conexao.cursor()
    try:
        cursor.execute("SELECT nome, descricao FROM categorias WHERE id_categoria = %s", (id_cat,))
        atual = cursor.fetchone()

        if not atual:
            print(f"Categoria com ID {id_cat} não encontrada.")
            return

        print(f"Nome atual: {atual[0]}")
        novo_nome = input("Novo nome (pressione Enter para manter o atual): ").strip()
        novo_nome = novo_nome if novo_nome else atual[0]

        desc_atual = atual[1] if atual[1] else ""
        print(f"Descrição atual: {desc_atual if desc_atual else 'Sem descrição'}")
        nova_desc = input("Nova descrição (pressione Enter para manter a atual): ").strip()
        nova_desc = nova_desc if nova_desc else atual[1]

        sql = "UPDATE categorias SET nome = %s, descricao = %s WHERE id_categoria = %s"
        cursor.execute(sql, (novo_nome, nova_desc, id_cat))
        conexao.commit()
        print("Categoria atualizada com sucesso!")
    except IntegrityError:
        conexao.rollback()
        print("Erro de integridade: Já existe outra categoria com esse nome.")
    except DataError as erro:
        conexao.rollback()
        print(f"Dados inválidos ou muito longos: {erro}")
    except Error as erro:
        conexao.rollback()
        print(f"Erro ao atualizar categoria: {erro}")
    finally:
        cursor.close()


def excluir_categorias(conexao):
    print("\n--- EXCLUIR CATEGORIA ---")
    if not listar_categorias(conexao):
        return
# ==============================================================================
# ETAPA 5 - CRUD ENTIDADE 2: PRODUTOS
# ==============================================================================

def cadastrar_produtos(conexao):
    print("\n--- CADASTRAR NOVO PRODUTO ---")
    print("Selecione uma categoria existente para o produto:")
    if not listar_categorias(conexao):
        print("Cadastre pelo menos uma categoria antes de cadastrar produtos.")
        return

    id_categoria = ler_inteiro("\nID da categoria do produto: ")
    nome = input("Nome do produto: ").strip()
    if not nome:
        print("O nome do produto é obrigatório.")
        return

    preco = ler_decimal("Preço unitário (R$): ")
    estoque = ler_inteiro("Quantidade em estoque: ")

    cursor = conexao.cursor()
    sql = """
        INSERT INTO produtos (nome, preco, estoque, id_categoria)
        VALUES (%s, %s, %s, %s)
    """
    try:
        cursor.execute(sql, (nome, preco, estoque, id_categoria))
        conexao.commit()
        print(f"Produto '{nome}' cadastrado com sucesso! (ID: {cursor.lastrowid})")
    except IntegrityError as erro:
        conexao.rollback()
        print("Erro de integridade: Verifique se o ID da categoria existe e se preço > 0 e estoque >= 0.")
        print(f"Detalhe técnico: {erro.msg}")
    except DataError as erro:
        conexao.rollback()
        print(f"Erro de formato ou limite numérico excedido: {erro}")
    except Error as erro:
        conexao.rollback()
        print(f"Erro ao cadastrar produto: {erro}")
    finally:
        cursor.close()


def listar_produtos(conexao):
    print("\n--- LISTA DE PRODUTOS ---")
    cursor = conexao.cursor()
    sql = "SELECT id_produto, nome, preco, estoque, id_categoria FROM produtos ORDER BY id_produto"
    try:
        cursor.execute(sql)
        registros = cursor.fetchall()

        if not registros:
            print("Nenhum produto cadastrado.")
            return False

        print(f"{'ID':<5} | {'PRODUTO':<25} | {'PREÇO':<12} | {'ESTOQUE':<8} | {'ID CAT.'}")
        print("-" * 70)
        for prod in registros:
            print(f"{prod[0]:<5} | {prod[1]:<25} | R$ {prod[2]:<9.2f} | {prod[3]:<8} | {prod[4]}")
        return True
    except Error as erro:
        print(f"Erro ao listar produtos: {erro}")
    finally:
        cursor.close()
    return False


def consultar_produtos(conexao):
    print("\n--- CONSULTAR PRODUTO POR ID ---")
    id_prod = ler_inteiro("Informe o ID do produto: ")

    cursor = conexao.cursor()
    sql = """
        SELECT p.id_produto, p.nome, p.preco, p.estoque, p.data_cadastro, c.nome
        FROM produtos p
        INNER JOIN categorias c ON p.id_categoria = c.id_categoria
        WHERE p.id_produto = %s
    """
    try:
        cursor.execute(sql, (id_prod,))
        produto = cursor.fetchone()

        if produto:
            print(f"\nID: {produto[0]}")
            print(f"Nome: {produto[1]}")
            print(f"Preço: R$ {produto[2]:.2f}")
            print(f"Estoque: {produto[3]} unidades")
            print(f"Data de Cadastro: {produto[4].strftime('%d/%m/%Y %H:%M')}")
            print(f"Categoria: {produto[5]}")
        else:
            print(f"Nenhum produto encontrado com o ID {id_prod}.")
    except Error as erro:
        print(f"Erro ao consultar produto: {erro}")
    finally:
        cursor.close()


def atualizar_produtos(conexao):
    print("\n--- ATUALIZAR PRODUTO ---")
    if not listar_produtos(conexao):
        return

    id_prod = ler_inteiro("\nInforme o ID do produto que deseja atualizar: ")
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "SELECT nome, preco, estoque, id_categoria FROM produtos WHERE id_produto = %s",
            (id_prod,)
        )
        atual = cursor.fetchone()

        if not atual:
            print(f"Produto com ID {id_prod} não encontrada.")
            return

        print(f"Nome atual: {atual[0]}")
        novo_nome = input("Novo nome (Enter para manter): ").strip()
        novo_nome = novo_nome if novo_nome else atual[0]

        print(f"Preço atual: R$ {atual[1]:.2f}")
        novo_preco_str = input("Novo preço (Enter para manter): ").strip().replace(",", ".")
        if novo_preco_str:
            try:
                novo_preco = float(novo_preco_str)
            except ValueError:
                print("Preço inválido! Operação cancelada.")
                return
        else:
            novo_preco = float(atual[1])

        print(f"Estoque atual: {atual[2]}")
        novo_est_str = input("Novo estoque (Enter para manter): ").strip()
        if novo_est_str:
            try:
                novo_estoque = int(novo_est_str)
            except ValueError:
                print("Estoque inválido! Operação cancelada.")
                return
        else:
            novo_estoque = int(atual[2])

        print(f"\nID da Categoria atual: {atual[3]}")
        listar_categorias(conexao)
        nova_cat_str = input("Novo ID de categoria (Enter para manter): ").strip()
        if nova_cat_str:
            try:
                nova_categoria = int(nova_cat_str)
            except ValueError:
                print("ID de categoria inválido! Operação cancelada.")
                return
        else:
            nova_categoria = int(atual[3])

        sql = """
            UPDATE produtos
            SET nome = %s, preco = %s, estoque = %s, id_categoria = %s
            WHERE id_produto = %s
        """
        cursor.execute(sql, (novo_nome, novo_preco, novo_estoque, nova_categoria, id_prod))
        conexao.commit()
        print("Produto atualizado com sucesso!")
    except IntegrityError as erro:
        conexao.rollback()
        print("Erro de integridade: Categoria inexistente ou valores fora das regras (preço > 0, estoque >= 0).")
        print(f"Detalhe técnico: {erro.msg}")
    except DataError as erro:
        conexao.rollback()
        print(f"Dados inválidos: {erro}")
    except Error as erro:
        conexao.rollback()
        print(f"Erro ao atualizar produto: {erro}")
    finally:
        cursor.close()


def excluir_produtos(conexao):
    print("\n--- EXCLUIR PRODUTO ---")
    if not listar_produtos(conexao):
        return

    id_prod = ler_inteiro("\nInforme o ID do produto que deseja excluir: ")
    cursor = conexao.cursor()
    try:
        cursor.execute("SELECT nome FROM produtos WHERE id_produto = %s", (id_prod,))
        registro = cursor.fetchone()

        if not registro:
            print(f"Produto com ID {id_prod} não encontrado.")
            return

        confirmacao = input(f"Tem certeza que deseja excluir '{registro[0]}'? (S/N): ").strip().upper()
        if confirmacao != "S":
            print("Exclusão cancelada.")
            return

        cursor.execute("DELETE FROM produtos WHERE id_produto = %s", (id_prod,))
        conexao.commit()
        print("Produto excluído com sucesso!")
    except Error as erro:
        conexao.rollback()
        print(f"Erro ao excluir produto: {erro}")
    finally:
        cursor.close()


# ==============================================================================
# ETAPA 6 - CONSULTA ENVOLVENDO AS DUAS ENTIDADES (INNER JOIN)
# ==============================================================================

def listar_relacionamentos(conexao):
    print("\n--- CATÁLOGO COMPLETO (PRODUTOS E SUAS CATEGORIAS - INNER JOIN) ---")
    cursor = conexao.cursor()
    sql = """
        SELECT
            p.id_produto,
            p.nome AS produto_nome,
            c.nome AS categoria_nome,
            p.preco,
            p.estoque
        FROM produtos p
        INNER JOIN categorias c ON p.id_categoria = c.id_categoria
        ORDER BY c.nome ASC, p.nome ASC
    """
    try:
        cursor.execute(sql)
        resultados = cursor.fetchall()

        if not resultados:
            print("Nenhum produto vinculado a categorias encontrado.")
            return

        print(f"{'ID':<5} | {'PRODUTO':<25} | {'CATEGORIA':<20} | {'PREÇO':<12} | {'ESTOQUE'}")
        print("-" * 80)
        for linha in resultados:
            print(f"{linha[0]:<5} | {linha[1]:<25} | {linha[2]:<20} | R$ {linha[3]:<9.2f} | {linha[4]} un.")
    except ProgrammingError as erro:
        print(f"Erro na estrutura da consulta JOIN: {erro}")
    except Error as erro:
        print(f"Erro ao consultar relacionamentos: {erro}")
    finally:
        cursor.close()
    id_cat = ler_inteiro("\nInforme o ID da categoria que deseja excluir: ")
    cursor = conexao.cursor()
    try:
        cursor.execute("SELECT nome FROM categorias WHERE id_categoria = %s", (id_cat,))
        registro = cursor.fetchone()

        if not registro:
            print(f"Categoria com ID {id_cat} não encontrada.")
            return

        confirmacao = input(f"Tem certeza que deseja excluir '{registro[0]}'? (S/N): ").strip().upper()
        if confirmacao != "S":
            print("Exclusão cancelada.")
            return

        cursor.execute("DELETE FROM categorias WHERE id_categoria = %s", (id_cat,))
        conexao.commit()
        print("Categoria excluída com sucesso!")
    except IntegrityError:
        conexao.rollback()
        print("Não é possível excluir esta categoria pois existem produtos vinculados a ela.")
    except Error as erro:
        conexao.rollback()
        print(f"Erro ao excluir categoria: {erro}")
    finally:
        cursor.close()
# ==============================================================================
# ETAPA 5 - CRUD ENTIDADE 2: PRODUTOS
# ==============================================================================

def cadastrar_produtos(conexao):
    print("\n--- CADASTRAR NOVO PRODUTO ---")
    print("Selecione uma categoria existente para o produto:")
    if not listar_categorias(conexao):
        print("Cadastre pelo menos uma categoria antes de cadastrar produtos.")
        return

    id_categoria = ler_inteiro("\nID da categoria do produto: ")
    nome = input("Nome do produto: ").strip()
    if not nome:
        print("O nome do produto é obrigatório.")
        return

    preco = ler_decimal("Preço unitário (R$): ")
    estoque = ler_inteiro("Quantidade em estoque: ")

    cursor = conexao.cursor()
    sql = """
        INSERT INTO produtos (nome, preco, estoque, id_categoria)
        VALUES (%s, %s, %s, %s)
    """
    try:
        cursor.execute(sql, (nome, preco, estoque, id_categoria))
        conexao.commit()
        print(f"Produto '{nome}' cadastrado com sucesso! (ID: {cursor.lastrowid})")
    except IntegrityError as erro:
        conexao.rollback()
        print("Erro de integridade: Verifique se o ID da categoria existe e se preço > 0 e estoque >= 0.")
        print(f"Detalhe técnico: {erro.msg}")
    except DataError as erro:
        conexao.rollback()
        print(f"Erro de formato ou limite numérico excedido: {erro}")
    except Error as erro:
        conexao.rollback()
        print(f"Erro ao cadastrar produto: {erro}")
    finally:
        cursor.close()


def listar_produtos(conexao):
    print("\n--- LISTA DE PRODUTOS ---")
    cursor = conexao.cursor()
    sql = "SELECT id_produto, nome, preco, estoque, id_categoria FROM produtos ORDER BY id_produto"
    try:
        cursor.execute(sql)
        registros = cursor.fetchall()

        if not registros:
            print("Nenhum produto cadastrado.")
            return False

        print(f"{'ID':<5} | {'PRODUTO':<25} | {'PREÇO':<12} | {'ESTOQUE':<8} | {'ID CAT.'}")
        print("-" * 70)
        for prod in registros:
            print(f"{prod[0]:<5} | {prod[1]:<25} | R$ {prod[2]:<9.2f} | {prod[3]:<8} | {prod[4]}")
        return True
    except Error as erro:
        print(f"Erro ao listar produtos: {erro}")
    finally:
        cursor.close()
    return False


def consultar_produtos(conexao):
    print("\n--- CONSULTAR PRODUTO POR ID ---")
    id_prod = ler_inteiro("Informe o ID do produto: ")

    cursor = conexao.cursor()
    sql = """
        SELECT p.id_produto, p.nome, p.preco, p.estoque, p.data_cadastro, c.nome
        FROM produtos p
        INNER JOIN categorias c ON p.id_categoria = c.id_categoria
        WHERE p.id_produto = %s
    """
    try:
        cursor.execute(sql, (id_prod,))
        produto = cursor.fetchone()

        if produto:
            print(f"\nID: {produto[0]}")
            print(f"Nome: {produto[1]}")
            print(f"Preço: R$ {produto[2]:.2f}")
            print(f"Estoque: {produto[3]} unidades")
            print(f"Data de Cadastro: {produto[4].strftime('%d/%m/%Y %H:%M')}")
            print(f"Categoria: {produto[5]}")
        else:
            print(f"Nenhum produto encontrado com o ID {id_prod}.")
    except Error as erro:
        print(f"Erro ao consultar produto: {erro}")
    finally:
        cursor.close()


def atualizar_produtos(conexao):
    print("\n--- ATUALIZAR PRODUTO ---")
    if not listar_produtos(conexao):
        return

    id_prod = ler_inteiro("\nInforme o ID do produto que deseja atualizar: ")
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "SELECT nome, preco, estoque, id_categoria FROM produtos WHERE id_produto = %s",
            (id_prod,)
        )
        atual = cursor.fetchone()

        if not atual:
            print(f"Produto com ID {id_prod} não encontrado.")
            return

        print(f"Nome atual: {atual[0]}")
        novo_nome = input("Novo nome (Enter para manter): ").strip()
        novo_nome = novo_nome if novo_nome else atual[0]

        print(f"Preço atual: R$ {atual[1]:.2f}")
        novo_preco_str = input("Novo preço (Enter para manter): ").strip().replace(",", ".")
        if novo_preco_str:
            try:
                novo_preco = float(novo_preco_str)
            except ValueError:
                print("Preço inválido! Operação cancelada.")
                return
        else:
            novo_preco = float(atual[1])

        print(f"Estoque atual: {atual[2]}")
        novo_est_str = input("Novo estoque (Enter para manter): ").strip()
        if novo_est_str:
            try:
                novo_estoque = int(novo_est_str)
            except ValueError:
                print("Estoque inválido! Operação cancelada.")
                return
        else:
            novo_estoque = int(atual[2])

        print(f"\nID da Categoria atual: {atual[3]}")
        listar_categorias(conexao)
        nova_cat_str = input("Novo ID de categoria (Enter para manter): ").strip()
        if nova_cat_str:
            try:
                nova_categoria = int(nova_cat_str)
            except ValueError:
                print("ID de categoria inválido! Operação cancelada.")
                return
        else:
            nova_categoria = int(atual[3])

        sql = """
            UPDATE produtos
            SET nome = %s, preco = %s, estoque = %s, id_categoria = %s
            WHERE id_produto = %s
        """
        cursor.execute(sql, (novo_nome, novo_preco, novo_estoque, nova_categoria, id_prod))
        conexao.commit()
        print("Produto atualizado com sucesso!")
    except IntegrityError as erro:
        conexao.rollback()
        print("Erro de integridade: Categoria inexistente ou valores fora das regras (preço > 0, estoque >= 0).")
        print(f"Detalhe técnico: {erro.msg}")
    except DataError as erro:
        conexao.rollback()
        print(f"Dados inválidos: {erro}")
    except Error as erro:
        conexao.rollback()
        print(f"Erro ao atualizar produto: {erro}")
    finally:
        cursor.close()


def excluir_produtos(conexao):
    print("\n--- EXCLUIR PRODUTO ---")
    if not listar_produtos(conexao):
        return

    id_prod = ler_inteiro("\nInforme o ID do produto que deseja excluir: ")
    cursor = conexao.cursor()
    try:
        cursor.execute("SELECT nome FROM produtos WHERE id_produto = %s", (id_prod,))
        registro = cursor.fetchone()

        if not registro:
            print(f"Produto com ID {id_prod} não encontrado.")
            return

        confirmacao = input(f"Tem certeza que deseja excluir '{registro[0]}'? (S/N): ").strip().upper()
        if confirmacao != "S":
            print("Exclusão cancelada.")
            return

        cursor.execute("DELETE FROM produtos WHERE id_produto = %s", (id_prod,))
        conexao.commit()
        print("Produto excluído com sucesso!")
    except Error as erro:
        conexao.rollback()
        print(f"Erro ao excluir produto: {erro}")
    finally:
        cursor.close()


# ==============================================================================
# ETAPA 6 - CONSULTA ENVOLVENDO AS DUAS ENTIDADES (INNER JOIN)
# ==============================================================================

def listar_relacionamentos(conexao):
    print("\n--- CATÁLOGO COMPLETO (PRODUTOS E SUAS CATEGORIAS - INNER JOIN) ---")
    cursor = conexao.cursor()
    sql = """
        SELECT
            p.id_produto,
            p.nome AS produto_nome,
            c.nome AS categoria_nome,
            p.preco,
            p.estoque
        FROM produtos p
        INNER JOIN categorias c ON p.id_categoria = c.id_categoria
        ORDER BY c.nome ASC, p.nome ASC
    """
    try:
        cursor.execute(sql)
        resultados = cursor.fetchall()

        if not resultados:
            print("Nenhum produto vinculado a categorias encontrado.")
            return

        print(f"{'ID':<5} | {'PRODUTO':<25} | {'CATEGORIA':<20} | {'PREÇO':<12} | {'ESTOQUE'}")
        print("-" * 80)
        for linha in resultados:
            print(f"{linha[0]:<5} | {linha[1]:<25} | {linha[2]:<20} | R$ {linha[3]:<9.2f} | {linha[4]} un.")
    except ProgrammingError as erro:
        print(f"Erro na estrutura da consulta JOIN: {erro}")
    except Error as erro:
        print(f"Erro ao consultar relacionamentos: {erro}")
    finally:
        cursor.close()


# ==============================================================================
# ETAPA 8 - CONSTRUÇÃO DOS MENUS
# ==============================================================================

def menu_categorias(conexao):
    while True:
        print("\n===============================")
        print("      MENU DE CATEGORIAS       ")
        print("===============================")
        print("1. Cadastrar categoria")
        print("2. Listar todas as categorias")
        print("3. Consultar categoria por ID")
        print("4. Atualizar categoria")
        print("5. Excluir categoria")
        print("0. Voltar ao menu principal")

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            cadastrar_categorias(conexao)
        elif opcao == "2":
            listar_categorias(conexao)
        elif opcao == "3":
            consultar_categorias(conexao)
        elif opcao == "4":
            atualizar_categorias(conexao)
        elif opcao == "5":
            excluir_categorias(conexao)
        elif opcao == "0":
            break
        else:
            print("Opção inválida! Tente novamente.")


def menu_produtos(conexao):
    while True:
        print("\n===============================")
        print("       MENU DE PRODUTOS        ")
        print("===============================")
        print("1. Cadastrar produto")
        print("2. Listar todos os produtos")
        print("3. Consultar produto por ID")
        print("4. Atualizar produto")
        print("5. Excluir produto")
        print("0. Voltar ao menu principal")

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            cadastrar_produtos(conexao)
        elif opcao == "2":
            listar_produtos(conexao)
        elif opcao == "3":
            consultar_produtos(conexao)
        elif opcao == "4":
            atualizar_produtos(conexao)
        elif opcao == "5":
            excluir_produtos(conexao)
        elif opcao == "0":
            break
        else:
            print("Opção inválida! Tente novamente.")


def menu_principal(conexao):
    while True:
        print("\n========================================")
        print("    SISTEMA DE LOJA - MENU PRINCIPAL    ")
        print("========================================")
        print("1. Gerenciar Categorias")
        print("2. Gerenciar Produtos")
        print("3. Relatório: Produtos por Categoria (INNER JOIN)")
        print("0. Sair")

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            menu_categorias(conexao)
        elif opcao == "2":
            menu_produtos(conexao)
        elif opcao == "3":
            listar_relacionamentos(conexao)
        elif opcao == "0":
            print("Encerrando o sistema...")
            break
        else:
            print("Opção inválida! Tente novamente.")

if __name__ == "__main__":
    conexao_db = conectar()
    if conexao_db is not None:
        try:
            menu_principal(conexao_db)
        finally:
            if conexao_db.is_connected():
                conexao_db.close()
                print("Conexão com o banco de dados encerrada com segurança.")
    else:
        print("Aplicação encerrada devido à falha na conexão com o banco de dados.")