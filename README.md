![Capa do projeto](images/capa_perto_de_casa.jpg)

# 📍 Perto de Casa | Análise Geográfica para People Analytics


## 📌 Visão Geral

O **Perto de Casa** é um projeto desenvolvido em Python com o objetivo de identificar qual escritório de uma empresa está geograficamente mais próximo da residência de cada colaborador.

A solução utiliza informações de CEP para localizar colaboradores e escritórios, calcular distâncias geográficas e comparar o escritório atual com a alternativa mais próxima.

O projeto foi pensado para apoiar áreas de **Recursos Humanos e People Analytics** em análises relacionadas à mobilidade dos colaboradores e à distribuição geográfica dos escritórios.

A aplicação recebe uma base de colaboradores e uma base de escritórios em Excel e, após o processamento, gera uma nova planilha com as informações de localização, distâncias calculadas e escritórios recomendados.

## 🎯 Objetivo do Projeto

Disponibilizar uma solução que permita:

- Identificar geograficamente a localização aproximada dos colaboradores e escritórios.
- Calcular a distância entre a residência de cada colaborador e os escritórios disponíveis.
- Comparar a distância até o escritório atual com a distância até o escritório geograficamente mais próximo.
- Gerar uma base estruturada para apoiar análises de mobilidade e decisões relacionadas à distribuição dos colaboradores.

## 🛠️ Tecnologias e Ferramentas

| Tecnologia | Aplicação |
|---|---|
| Python | Desenvolvimento da solução e processamento dos dados |
| Pandas | Manipulação e estruturação das bases |
| Requests | Requisições às APIs de localização |
| OpenPyXL | Leitura e escrita de arquivos Excel |
| ViaCEP | Consulta de informações de endereço por CEP |
| Nominatim | Geocodificação de endereços e CEPs |
| OpenStreetMap | Base de dados geográficos utilizada pelo Nominatim |
| JSON | Armazenamento temporário das coordenadas em cache |
| Haversine | Cálculo de distâncias geográficas |

## ⚙️ Etapas do Projeto

### 1. Preparação das Bases

A solução utiliza um arquivo Excel com duas abas:

**Aba `colaboradores`**

Contém as informações dos colaboradores:

- `id_colaborador`
- `nome`
- `cpf`
- `cep_residencia`
- `escritorio_atual`

**Aba `escritorios`**

Contém as informações dos escritórios disponíveis:

- `id_escritorio`
- `nome_escritorio`
- `cep_escritorio`


### 2. Tratamento e Padronização dos CEPs

Antes de iniciar as consultas geográficas, os CEPs passam por uma etapa de padronização.

O processo contempla:

- Remoção de caracteres não numéricos.
- Correção de CEPs que perderam o zero à esquerda durante a manipulação no Excel.
- Validação do formato de oito dígitos.
- Identificação de valores inválidos ou ausentes.

Essa etapa ajuda a reduzir inconsistências e melhorar a qualidade das consultas realizadas nas APIs.

### 3. Geocodificação dos Endereços

Para transformar os CEPs em coordenadas geográficas, a solução utiliza duas fontes:

**ViaCEP**

Utilizada para consultar informações de endereço associadas aos CEPs brasileiros.

**Nominatim / OpenStreetMap**

Utilizado para realizar a geocodificação, convertendo informações de localização em coordenadas de latitude e longitude.

O processo considera diferentes informações de endereço para tentar localizar os CEPs com maior precisão.

Também foi implementado um mecanismo de tentativas automáticas para lidar com falhas temporárias nas consultas.

### 4. Otimização das Consultas com Cache

Como diferentes colaboradores podem compartilhar o mesmo CEP, realizar consultas repetidas seria desnecessário.

Para evitar esse comportamento, foi implementado um sistema de cache utilizando JSON.

O funcionamento consiste em:

- Identificar os CEPs únicos presentes nas duas bases.
- Consultar cada CEP uma única vez durante o processamento.
- Armazenar as coordenadas encontradas no arquivo `cache_ceps.json`.
- Reutilizar as coordenadas armazenadas em execuções futuras.

Essa abordagem reduz a quantidade de requisições externas e evita consultas repetidas para CEPs já processados.

### 5. Cálculo das Distâncias Geográficas

Com as coordenadas disponíveis, a solução calcula a distância entre a residência do colaborador e cada escritório cadastrado.

Para isso, é utilizada a **Fórmula de Haversine**, que permite calcular a distância aproximada entre dois pontos considerando a curvatura da Terra.

O cálculo é realizado em quilômetros e considera:

- Latitude e longitude da residência do colaborador.
- Latitude e longitude dos escritórios.
- Distância geográfica entre os pontos.

A solução identifica o escritório com a menor distância em linha reta e compara esse resultado com o escritório atual do colaborador.

### 6. Comparação e Recomendação

Após calcular as distâncias, são consolidadas as informações do escritório atual e do escritório geograficamente mais próximo.

A recomendação considera exclusivamente a menor distância geográfica entre os pontos, sem considerar tempo de deslocamento, trânsito, transporte público ou distância por vias terrestres.

Caso não seja possível localizar as coordenadas da residência, o registro recebe a indicação `NAO_LOCALIZADO`.

## 📊 Resultado do Processamento

Ao final da execução, a solução gera o arquivo `estudo_resultado.xlsx`, contendo uma base estruturada com informações para análise.

Entre os principais campos estão:

| Campo | Descrição |
|---|---|
| `id_colaborador` | Identificação do colaborador |
| `nome` | Nome do colaborador |
| `cep_residencia` | CEP informado na base de entrada |
| `escritorio_atual` | Escritório atual do colaborador |
| `distancia_escritorio_atual_km` | Distância até o escritório atual |
| `escritorio_recomendado` | Escritório geograficamente mais próximo |
| `distancia_escritorio_recomendado_km` | Distância até o escritório recomendado |
| `latitude` | Latitude da localização identificada |
| `longitude` | Longitude da localização identificada |
| `bandeira` | Identificação da empresa ou marca |

![Exemplo do resultado em Excel](images/resultado_excel.png)

A planilha gerada pode ser utilizada como base para análises complementares, cruzamentos de informações e estudos de mobilidade corporativa.

## 🔍 Demonstração da Solução

O projeto disponibiliza tanto o código-fonte em Python quanto o arquivo Excel gerado pelo processamento.

**Fluxo geral da solução:**

![Fluxo do projeto](images/fluxo_projeto.png)

**Exemplo de saída:**

![Resultado do processamento](images/resultado_excel.png)

## ⚠️ Limitações e Considerações

Alguns pontos devem ser considerados na interpretação dos resultados:

- **Precisão do CEP:** o CEP nem sempre representa o endereço exato de residência. Em determinadas regiões, pode corresponder a uma área ou trecho de uma via.
- **Distância em linha reta:** a Fórmula de Haversine calcula a distância geográfica entre dois pontos, não a distância real percorrida por ruas e estradas.
- **Disponibilidade das APIs:** alguns CEPs podem não ser encontrados ou não possuir informações geográficas suficientes para a localização.
- **Precisão da geocodificação:** os resultados dependem da qualidade e disponibilidade das informações nas bases utilizadas.
- **Critério de recomendação:** a escolha considera somente a menor distância geográfica, sem avaliar fatores operacionais ou individuais.

Portanto, a recomendação deve ser interpretada como uma referência geográfica para análises, e não como uma definição automática de local de trabalho.

## 🚀 Como Executar o Projeto

### 1. Pré-requisitos

- Python instalado.
- Arquivo Excel com as abas `colaboradores` e `escritorios`.
- Conexão com a internet para realizar as consultas às APIs.

### 2. Instalação das dependências

No terminal, execute:

```bash
pip install pandas requests openpyxl
```

### 3. Configuração do arquivo de entrada

Configure no código o caminho do arquivo Excel utilizado como entrada:

```python
INPUT_FILE = r"C:\caminho\para\seu\arquivo.xlsx"
```

Certifique-se de que o arquivo possui as duas abas e os campos esperados pela aplicação.

### 4. Execução

No terminal, navegue até a pasta do projeto e execute:

```bash
python nome_do_arquivo.py
```

Substitua `nome_do_arquivo.py` pelo nome do script Python disponibilizado no repositório.

Após a execução, será gerado o arquivo `estudo_resultado.xlsx` com os resultados do processamento. O arquivo `cache_ceps.json` será utilizado para armazenar as coordenadas consultadas.

## 📁 Estrutura do Projeto

```text
perto-de-casa/
│
├── images/
│   ├── capa_perto_de_casa.png
│   ├── fluxo_projeto.png
│   └── resultado_excel.png
│
├── README.md
├── nome_do_arquivo.py
└── requirements.txt
```

## 💡 Conclusão

O Perto de Casa demonstra como Python, APIs de geolocalização e técnicas de análise de dados podem ser combinados para desenvolver uma solução aplicável a desafios de People Analytics.

A automatização das consultas, o armazenamento de coordenadas em cache e o cálculo de distâncias permitem estruturar uma base que facilita a comparação entre a localização dos colaboradores e os escritórios disponíveis.

Mais do que apresentar resultados de um cenário específico, o objetivo deste projeto é disponibilizar uma solução que possa ser adaptada e utilizada em diferentes contextos corporativos.

---

**Desenvolvido por Diogo Casimiro**

[GitHub](https://github.com/dgdatadev) | [LinkedIn](https://www.linkedin.com/)
