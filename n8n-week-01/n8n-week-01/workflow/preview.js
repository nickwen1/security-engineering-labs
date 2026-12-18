// n8n Code node. Retrieve the original records independently of the model.
const batch = $('Screen articles').first().json;
const replies = $input.all();
if (replies.length !== 1) throw new Error("REPLY_COUNT");
const raw = replies[0].json.choices?.[0]?.message?.content;
if (typeof raw !== "string" || raw.length > 4096) throw new Error("BAD_ENVELOPE");
let decisions;
try {
  decisions = JSON.parse(raw);
} catch {
  throw new Error("INVALID_JSON");
}
if (!Array.isArray(decisions) || decisions.length !== batch.articles.length)
  throw new Error("INCOMPLETE_BATCH");
const stories = [];
for (const [i, d] of decisions.entries()) {
  if (!d || typeof d !== 'object' || Array.isArray(d) ||
      Object.keys(d).length !== 2 || !Object.hasOwn(d, 'index') || !Object.hasOwn(d, 'relevant') ||
      d.index !== i || typeof d.relevant !== 'boolean')
    throw new Error("INVALID_DECISION");
  if (d.relevant) {
    const {title, url} = batch.articles[i];
    stories.push({title, url});
  }
}
return [{json: {status: stories.length ? 'PREVIEW_ONLY' : 'NO_MATCH',
  duplicates: batch.duplicates, selected: stories.length, stories}}];
