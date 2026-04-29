# Pasta de Publicacao para GitHub

Esta pasta organiza a preparacao do material que vai para o GitHub.

Objetivo:

- servir como ponto central de revisao antes do primeiro commit publico;
- separar o pacote publico do que continua sendo apenas local/operacional;
- concentrar, dentro desta pasta, a estrutura que deve virar o repositorio publico.

## Como usar esta pasta

Use esta pasta como checklist e referencia de publicacao.

O pacote publico foi movido para dentro desta pasta. A raiz atual do workspace ficou reservada para arquivos locais, sensiveis, builds e operacao interna.

Se for iniciar o repositorio publico, use esta pasta como nova raiz do projeto a ser versionado.

## Deve ir para o GitHub

- .github/
- app/
- build_tools/
- config/ com apenas arquivos seguros para distribuicao, como config.py, launcher.json, version.json e arquivos de exemplo
- database/
- docs/ com apenas GUIA_PUBLICACAO_OPEN_SOURCE.md
- migrations/
- scripts/
- .gitignore
- Complete.spec
- drive_utils.py
- launcher.py
- LICENSE
- README.md
- requirements.txt
- run.py
- SECURITY.md
- SUPPORT.md

## Revisar antes de decidir publicar

- memoria.md
- data/samples/ se existir material realmente anonimizado e util para teste
- arquivos de build auxiliares que nao contenham caminho, segredo ou operacao interna sensivel

## Nao deve ir para o GitHub

- .env
- .venv/
- .vscode/ se contiver ajustes apenas locais
- app.db
- backups/
- build/
- certs/
- dist/
- logs/
- __pycache__/
- pyinstaller_build.log
- config/arconfig.cfg
- config/credentials.json
- config/secret.key
- config/token.pickle
- qualquer dump SQL real
- qualquer XML fiscal real
- qualquer certificado, token, chave ou credencial

## Observacao importante

O arquivo README.md desta pasta e o README publico real do projeto.

Este manifesto existe apenas para explicar a organizacao da publicacao e deixar claro o que entra ou nao no pacote open source.
