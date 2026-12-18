// Deterministic stand-in for the LM Studio response envelope. No network access.
const decisions = $input.first().json.articles.map(a => ({
  index: a.index, relevant: a.url === 'https://example.org/lender-outage'
}));
return [{json: {choices: [{message: {content: JSON.stringify(decisions)}}]}}];
