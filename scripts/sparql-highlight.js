/* global hexo */
// Colors ```sparql code blocks. highlight.js has no SPARQL grammar, and hexo-util
// only highlights languages listed in its alias table (anything else falls back to
// plaintext), so this adds a small grammar to the same highlight.js instance that
// hexo-util uses and lists it in that table. Loaded automatically by Hexo
// (everything in scripts/ is). The class names are ones the theme's color scheme
// (cactus "rainbow") already colors: keyword, variable, string, attr, title, link.
'use strict';

const path = require('path');
const utilDir = path.dirname(require.resolve('hexo-util'));
const hljs = require(require.resolve('highlight.js', { paths: [utilDir] }));
const alias = require(path.join(utilDir, '..', 'highlight_alias.json'));

function sparql(hljs) {
  const NAME = '[A-Za-z][\\w-]*(?:\\.[\\w-]+)*';
  return {
    name: 'SPARQL',
    aliases: ['rq'],
    case_insensitive: true,
    keywords: {
      $pattern: /[A-Za-z_]\w*/,
      keyword: 'BASE PREFIX SELECT DISTINCT REDUCED CONSTRUCT DESCRIBE ASK FROM NAMED WHERE ' +
        'ORDER BY ASC DESC LIMIT OFFSET GROUP HAVING VALUES OPTIONAL UNION MINUS GRAPH SERVICE ' +
        'SILENT FILTER BIND AS NOT EXISTS IN UNDEF INSERT DELETE DATA WITH USING LOAD CLEAR DROP ' +
        'CREATE ADD MOVE COPY TO INTO DEFAULT ALL a',
      literal: 'true false',
      built_in: 'COUNT SUM MIN MAX AVG SAMPLE GROUP_CONCAT SEPARATOR STR LANG LANGMATCHES DATATYPE ' +
        'BOUND IRI URI BNODE RAND ABS CEIL FLOOR ROUND CONCAT STRLEN UCASE LCASE ENCODE_FOR_URI ' +
        'CONTAINS STRSTARTS STRENDS STRBEFORE STRAFTER YEAR MONTH DAY HOURS MINUTES SECONDS ' +
        'TIMEZONE TZ NOW UUID STRUUID MD5 SHA1 SHA256 SHA384 SHA512 COALESCE IF STRLANG STRDT ' +
        'SAMETERM ISIRI ISURI ISBLANK ISLITERAL ISNUMERIC REGEX SUBSTR REPLACE'
    },
    contains: [
      hljs.HASH_COMMENT_MODE,
      { scope: 'link', match: /<[^<>"{}|^`\\\s]*>/ },            // <https://...>
      hljs.QUOTE_STRING_MODE,
      hljs.APOS_STRING_MODE,
      { scope: 'variable', match: /[?$][A-Za-z_]\w*/ },          // ?lake
      { scope: 'title.function',                                 // geof:metricDistance(
        match: new RegExp(`(?:${NAME})?:${NAME}(?=\\s*\\()`) },
      { scope: 'attr', match: new RegExp(`(?:${NAME})?:(?:${NAME})?`) }, // osmkey:name, osmkey:
      { scope: 'number', match: /\b\d+(?:\.\d+)?(?:e[+-]?\d+)?\b/ }
    ]
  };
}

hljs.registerLanguage('sparql', sparql);
for (const name of ['sparql', 'rq']) alias.aliases[name] = 'sparql';
if (!alias.languages.includes('sparql')) alias.languages.push('sparql');
