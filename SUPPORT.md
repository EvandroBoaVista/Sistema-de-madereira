# Suporte

Status do projeto: arquivado e sem manutencao ativa.

Este repositorio foi publicado apenas como referencia tecnica, auditoria, estudo e forks da comunidade. Nao existe canal oficial de suporte, consultoria, implantacao, treinamento, SLA, compromisso de correcao ou atendimento operacional.

Repositorio publico oficial: [Sistema-de-madereira](https://github.com/EvandroBoaVista/Sistema-de-madereira)

O projeto publico deve ser entendido como descontinuado, incompleto e ainda assim grande parte funcional para estudo tecnico, adaptacoes e forks sob responsabilidade integral de quem o reutilizar.

## Termos de uso

Ao acessar, copiar, executar, estudar, modificar, distribuir ou manter um fork deste repositorio, o usuario declara ciencia e concordancia com as condicoes abaixo:

- o software e fornecido no estado em que se encontra;
- nao existe garantia de funcionamento, disponibilidade, adequacao tecnica ou adequacao juridica;
- nao existe obrigacao de suporte, resposta, manutencao ou correcao de defeitos;
- qualquer uso real, comercial, fiscal, contabil ou operacional ocorre por conta e risco exclusivo de quem utilizar o codigo;
- toda validacao de regras fiscais, comerciais, tributarias, contabeis, de seguranca e de conformidade e responsabilidade exclusiva de quem operar o sistema ou seu fork;
- quem decidir reutilizar este codigo assume integralmente testes, homologacao, auditoria, manutencao e eventuais consequencias do uso.

Esses termos complementam, mas nao substituem, a licenca MIT e a politica publica de abandono do projeto.

## Aviso fiscal conhecido

Existe um comportamento conhecido no modulo fiscal em que o sistema pode permitir emissao de nota com valor inferior ao pedido ou ao contexto comercial esperado. Nao ha correcao planejada neste repositorio arquivado.

## Faturamento e integracao fiscal externa

O fluxo de faturamento/emissao fiscal deste projeto permanece em grande parte funcional, mas e incompleto e nao contem todas as travas, validacoes e salvaguardas necessarias para todos os cenarios operacionais, comerciais, fiscais e tributarios.

Se alguem decidir usar esse fluxo, assume integralmente os riscos da emissao, do faturamento, da conferencia de valores, da configuracao tributaria e das consequencias operacionais ou juridicas decorrentes do uso.

Quando houver dependencia de UniNFe, UniDANFE, UniMake ou ferramenta equivalente, o download, a instalacao, a configuracao local, o certificado digital, a homologacao e a validacao com a SEFAZ sao responsabilidade exclusiva do operador do sistema ou do mantenedor do fork.

## O que isso significa na pratica

- Issues e pull requests podem permanecer sem resposta.
- Nao existe compromisso de corrigir bugs conhecidos, inclusive no modulo fiscal.
- Nao ha garantia de compatibilidade com Windows, banco, emissao fiscal, Google Drive, launcher, builds ou qualquer integracao externa.
- Nao ha compromisso de adequacao contabil, fiscal, tributaria, trabalhista ou juridica.
- O uso em producao depende exclusivamente de validacao tecnica e juridica de quem decidir reutilizar o codigo.

## Limite de responsabilidade

Na maxima extensao permitida pela legislacao aplicavel:

- os autores e publicadores deste repositorio nao assumem responsabilidade por perdas, danos, autuacoes, multas, passivos, erros de emissao, divergencias comerciais, falhas de integracao, indisponibilidade ou qualquer outro efeito decorrente do uso do software;
- a decisao de usar o sistema, inclusive em producao, e exclusivamente de quem o utiliza;
- se houver qualquer cliente, empresa ou terceiro ainda operando uma copia deste sistema, a continuidade do uso apos o encerramento do suporte passa a ser responsabilidade do operador dessa instancia.

## Encerramento oficial de suporte

Este repositorio deve ser tratado como projeto descontinuado. A postura publica recomendada e:

- descricao do repositorio com prefixo `[DEPRECATED/UNMAINTAINED]`;
- repositorio arquivado/read-only no GitHub quando a publicacao estiver pronta;
- ausencia de compromisso de aceitar issues, pull requests ou pedidos de correcao;
- comunicacao formal de encerramento de suporte se existir qualquer uso em producao vinculado ao mantenedor original.

## Antes de abrir qualquer issue publica

- Leia [README.md](README.md).
- Leia [docs/GUIA_PUBLICACAO_OPEN_SOURCE.md](docs/GUIA_PUBLICACAO_OPEN_SOURCE.md).
- Leia [SECURITY.md](SECURITY.md) se o assunto envolver seguranca.

## Nao publique dados reais

Nao envie em issues, pull requests ou discussoes publicas:

- chaves, tokens, segredos ou certificados;
- XMLs fiscais, backups SQL, logs operacionais ou dados pessoais;
- credenciais de banco, OAuth, Google Drive ou qualquer integracao externa.

Se voce precisa continuidade operacional, o caminho recomendado e manter um fork proprio e assumir a manutencao integral.
