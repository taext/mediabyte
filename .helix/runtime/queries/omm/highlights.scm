(comment) @comment
(link) @markup.link.url.omm
(media_reference) @constant.omm.reference
(hash_reference) @constant.omm.reference
(clip_separator) @punctuation.special.omm
(field_separator) @punctuation.delimiter

((field) @constant.numeric.omm
 (#match? @constant.numeric.omm "^([0-9]+[hms]){1,3}[ \t]*$"))

((field) @type.omm.title
 (#match? @type.omm.title "^([A-Z]|[0-9]+-[0-9]+_)"))

((field) @tag.omm
 (#not-match? @tag.omm "^([A-Z]|[0-9]+-[0-9]+_|([0-9]+[hms]){1,3}[ \t]*$)"))
