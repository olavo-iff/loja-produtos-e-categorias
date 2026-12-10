CREATE DATABASE IF NOT EXISTS loja_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE loja_db;

-- 1. Tabela PAI (precisa nascer primeiro porque não depende de ninguém)
CREATE TABLE IF NOT EXISTS categorias (
    id_categoria INT AUTO_INCREMENT,
    nome VARCHAR(100) NOT NULL,
    descricao VARCHAR(255),
    CONSTRAINT pk_categorias PRIMARY KEY (id_categoria),
    CONSTRAINT uq_categorias_nome UNIQUE (nome)
) ENGINE=InnoDB;

-- 2. Tabela FILHA (depende da tabela categorias existir)
CREATE TABLE IF NOT EXISTS produtos (
    id_produto INT AUTO_INCREMENT,
    nome VARCHAR(150) NOT NULL,
    preco DECIMAL(10, 2) NOT NULL,
    estoque INT NOT NULL DEFAULT 0,
    data_cadastro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_categoria INT NOT NULL,
    CONSTRAINT pk_produtos PRIMARY KEY (id_produto),
    CONSTRAINT chk_produtos_preco CHECK (preco > 0),
    CONSTRAINT chk_produtos_estoque CHECK (estoque >= 0),
    CONSTRAINT fk_produtos_categorias FOREIGN KEY (id_categoria)
        REFERENCES categorias (id_categoria)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE=InnoDB;