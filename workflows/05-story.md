Turn the concept model into acts.

Write `story.json`. Each act has a question, its answer, and `proof`: the id of the beat that makes the answer visible without narration. `covers` lists the concept ids the act delivers; every concept must be covered by some act.

`ending.type` must equal the genre's ending from `library/genres.json`, and `ending.text` must satisfy its test. A lecture ends with a prediction the viewer can make, not with a recommendation. A pitch ends with what becomes possible and where it stops. Do not bolt a business decision onto an explanation.

`subject` is the one thing the viewer follows across the whole deck. Write the headlines in order and read them alone: a silent viewer should follow the turn. Then read the notes alone. If two neighbouring beats could swap without loss, merge them or repair the link.
