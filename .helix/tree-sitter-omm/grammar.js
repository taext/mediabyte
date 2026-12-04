module.exports = grammar({
  name: "omm",

  extras: _ => [/[ \t\r\n]+/],

  rules: {
    source_file: $ => repeat(choice(
      $.comment,
      $.link,
      $.media_reference,
      $.hash_reference,
      $.clip_separator,
      $.field_separator,
      $.field,
    )),

    comment: _ => token(/#[^\r\n]*/),
    link: _ => token(/https?:\/\/[^\s]+/),
    media_reference: _ => token(/(y\.[a-zA-Z0-9_-]{11}|[ab]\.[a-zA-Z0-9_-]+)/),
    hash_reference: _ => token(/o\.[a-zA-Z0-9]+/),
    clip_separator: _ => "..",
    field_separator: _ => ".",
    field: _ => token(/[^\s.#][^\r\n.#]*/),
  },
});
