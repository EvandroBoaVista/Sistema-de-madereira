<!-- markdownlint-disable MD031 -->

# [DEPRECATED/UNMAINTAINED] Sistema de Gestao

Status: arquivado e sem manutencao ativa.

Este repositorio foi aberto apenas como referencia tecnica e base para forks. Nao existe suporte oficial, SLA, compromisso de manutencao, garantia de funcionamento ou promessa de adequacao operacional, fiscal, contabil ou juridica.

## AVISO IMPORTANTE (DISCLAIMER)

Este repositorio possui um comportamento conhecido no modulo fiscal: ele pode permitir a emissao de nota com valor inferior ao pedido ou ao contexto comercial esperado pela operacao. Esse comportamento e tratado aqui como risco conhecido e nao ha correcao planejada neste repositorio arquivado.

O uso deste software em ambiente real e de inteira responsabilidade de quem decidir executa-lo, adapta-lo, distribuir um fork ou emitir documentos fiscais com base nele. Antes de qualquer uso em producao, valide regras fiscais, regras comerciais, conciliacao de valores e integridade dos documentos gerados.

A licenca MIT incluida neste repositorio contem clausula expressa de ausencia de garantia e limitacao de responsabilidade. Isso ajuda a registrar a postura de abandono e nao suporte, mas nao substitui avaliacao juridica propria de quem publicar ou operar um fork.

## Leitura obrigatoria

- [docs/GUIA_PUBLICACAO_OPEN_SOURCE.md](docs/GUIA_PUBLICACAO_OPEN_SOURCE.md)
- [LICENSE](LICENSE)
- [SUPPORT.md](SUPPORT.md)
- [SECURITY.md](SECURITY.md)

## Resumo tecnico

- Backend Flask com factory central em `app/__init__.py`.
- Modelos centralizados em `app/models.py`.
- Interface web em Jinja2 + Bootstrap + JavaScript.
- Launcher Windows em Tkinter.
- Banco principal em MySQL via PyMySQL, com fallback SQLite.
- Tempo real via SSE.
- Modulo fiscal NF-e e integracoes externas sensiveis.

## Pasta docs

A pasta `docs/` foi reduzida propositalmente para conter apenas o guia de publicacao open source. O restante do contexto tecnico agora fica concentrado no codigo, em `memoria.md` e nos arquivos institucionais da raiz.

## Execucao local minima

```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
flask db upgrade
python run.py
```

Arquivos de exemplo:

- [config/arconfig.example.cfg](config/arconfig.example.cfg)
- [config/credentials.example.json](config/credentials.example.json)

## Backup sanitizado para publicacao

Para gerar um dump local sem dados operacionais e com apenas o acesso `admin/1234`:

```bash
python .\scripts\generate_open_source_admin_backup.py
```

O arquivo e gravado em `backups/` e fica fora do repositorio publico pelo `.gitignore`.

## O que nao publicar

- `config/credentials.json`
- `config/token.pickle`
- `config/secret.key`
- `config/arconfig.cfg`
- `certs/`
- `backups/`
- `bkp/`
- `data/xmls/`
- qualquer dado real de clientes, fornecedores, notas, XMLs, logs ou segredos
