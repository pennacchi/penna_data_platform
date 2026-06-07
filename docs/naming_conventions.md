# Naming Conventions

Regras iniciais para nomes padronizados usados nos contratos YAML e na camada
`bronze` do dbt:

- Use `snake_case` em minúsculas para datasets, tabelas e campos padronizados.
- Campos de chave primária e chave estrangeira devem terminar com `_id`.
- Campos booleanos devem começar com `is_`, `has_` ou outro prefixo verbal claro.
- Campos de data devem terminar com `_date`.
- Campos de timestamp devem terminar com `_at`.
- Códigos devem terminar com `_code`.
- Status devem terminar com `_status`.
- Valores monetários agregados ou descontos devem terminar com `_amount`.
- A camada `raw` mantém os nomes vindos da origem; a camada `bronze` aplica os
  nomes padronizados declarados no contrato.
