// n8n Code node, Run Once for All Items. Fixture policy for example.org only.
const items = $input.all();
if (items.length < 1 || items.length > 30) throw new Error("BATCH_SIZE");
const seen = new Set();
const articles = [];
for (const item of items) {
  const {title, text, url} = item.json;
  // A narrow exact origin and simple paths. Never request these URLs.
  if (typeof url !== 'string' || url.length > 250 ||
      !/^https:\/\/example\.org\/[A-Za-z0-9_-]+(?:\/[A-Za-z0-9_-]+)*$/.test(url))
    throw new Error("SOURCE_REJECTED");
  if (typeof title !== 'string' || !title.trim() || title.length > 160 ||
      /[\u0000-\u001f\u007f]/.test(title) ||
      typeof text !== 'string' || !text.trim() || text.length > 1500)
    throw new Error("ARTICLE_REJECTED");
  if (seen.has(url)) continue;
  seen.add(url);
  articles.push({index: articles.length, title: title.trim(), text, url});
}
// One item per batch. Only the smaller 'prompt' array goes to the model.
const prompt = articles.map(({index, title, text}) => ({index, title, text}));
return [{json: {articles, prompt, duplicates: items.length - articles.length}}];
