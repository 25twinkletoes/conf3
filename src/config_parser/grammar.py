"""Грамматика учебного конфигурационного языка для парсера Lark."""

GRAMMAR = r"""
?start: statement*

?statement: const_decl
          | dict_block

const_decl: "var" NAME "=" value

dict_block: "{" dict_entry* "}"

dict_entry: NAME "-" value "."

?value: NUMBER        -> number
      | dict_block
      | const_eval

const_eval: "!" "(" NAME ")"

NAME: /[a-zA-Z][a-zA-Z0-9]*/
NUMBER: /[+-]?\d+\.\d+/

COMMENT: /\|#[\s\S]*?#\|/

%import common.WS
%ignore WS
%ignore COMMENT
"""
