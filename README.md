# Terreno · Portal interno de ambientes

Portal de autoatendimento para equipes em Kubernetes, inclusive clusters EKS. O usuário escolhe time, ambiente e porte e baixa um recurso `XWorkspace`. A equipe de plataforma revisa o arquivo no Git antes de reconciliá-lo com o Crossplane. O portal funciona sem credenciais AWS ou kubeconfig.

![Solicitação de ambiente](docs/config.png)

## Contrato da plataforma

| Porte | CPU solicitada | Memória solicitada | Pods |
| --- | --- | --- | --- |
| small | 1 | 2 GiB | 5 |
| medium | 2 | 4 GiB | 10 |

- O nome do time aceita de 3 a 24 caracteres, começa com letra minúscula e termina em letra ou número. Hífens são permitidos no meio. A API rejeita campos extras.
- `dev` e `test` são os únicos ambientes. O nome `ws-<time>-<ambiente>` permanece igual ao mudar o porte. A revisão deve assegurar uma única solicitação por par e preservar o time e o ambiente de recursos existentes.
- A [composição](crossplane/composition.yaml) entrega objetos `Namespace` e `ResourceQuota` via provider-kubernetes. O namespace exige o perfil de segurança `restricted`. Os workloads precisam definir pedidos de CPU e memória. As cotas limitam a soma dos pedidos e a quantidade de Pods.

![Manifesto de desenvolvimento](docs/dev.png)
![Manifesto de testes](docs/test.png)

## Executar o portal

### Execução local

Com Python 3.12, na raiz do projeto, execute os comandos abaixo. A interface fica em [localhost:8000](http://localhost:8000).

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

Use `python -m pytest -q` para executar os testes.

O [exemplo medium](examples/medium.yaml) corresponde ao download da última tela. Os testes da API verificam a estabilidade do nome, ambientes distintos e entradas rejeitadas.

## Validar a composição localmente

Com Crossplane CLI 1.20, Kubeconform 0.7 e um runtime Docker, execute `bash verify.sh`. A função Patch and Transform 0.8.2 processa os exemplos. O verificador compara o nome e as cotas e valida os manifestos Kubernetes extraídos. Para um processo local da função em modo Development, passe como argumento o caminho do arquivo Function anotado para esse modo.

## Integração com um cluster

A equipe de plataforma precisa de Crossplane 1.x, provider-kubernetes com `Object` v1alpha2 e um ProviderConfig chamado `workload`, autorizado a gerenciar namespaces e cotas no destino. O [laboratório AWS](https://github.com/demetriusvasconcelosdev/aws-compute-lab) contém a base de EKS. O portal não instala esses componentes.

1. Registre a [função](crossplane/function.yaml) e a [definição](crossplane/definition.yaml). Aguarde a função saudável e o tipo disponível.
2. Registre a composição e revise o YAML baixado. O recurso é de escopo de cluster. Restrinja sua aplicação à equipe de plataforma.
3. Após reconciliar o [exemplo dev](examples/small.yaml), confira `kubectl get quota -n ws-catalogo-dev`. A cota pode precisar de nova reconciliação até que o namespace exista.

Remover um recurso gerenciado pode excluir o namespace e seu conteúdo. Revise a política de exclusão antes de operar com dados persistentes. O teste local cobre a renderização e os esquemas, sem aplicação em um cluster real.

## Contrato da API

Abra o [Swagger UI](http://localhost:8000/docs) com o serviço em execução ou consulte o [OpenAPI versionado](docs/openapi.json). A rota `GET /health` informa se o processo está ativo.

<details><summary>Visualizar o Swagger local</summary>

![Operações no Swagger UI](docs/swagger.png)

</details>

## Separação das regras

[Team, Workspace e Size](domain.py) definem a identidade do ambiente e as cotas sem importar FastAPI ou YAML. O [caso de uso](application.py) depende de uma porta de renderização. O [adaptador Crossplane](adapters.py) produz o recurso composto. A resposta HTTP inclui a cota calculada pelo domínio para que o cliente possa revisá-la. A verificação local compara os recursos produzidos pelo Crossplane com essa política e confere os rótulos de segurança do namespace.
