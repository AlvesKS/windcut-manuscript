#set par.line(
  numbering: n => text(size: 7pt, fill: gray)[#n],
  number-clearance: 6pt,
  numbering-scope: "document",
)

#show heading.where(level: 1): set text(weight: 700)
#show heading.where(level: 2): set text(weight: 700)
#show figure.caption: set align(left)
