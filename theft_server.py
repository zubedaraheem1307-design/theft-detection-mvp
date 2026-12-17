"""MCP server for the AI-Based Electricity Theft and Anomaly Detection System."""
import json, math, os, re
from collections import Counter
from datetime import date
import numpy as np
from mcp.server.mcpserver import MCPServer

server = MCPServer('theft-detection', version='1.0',
                   instructions='Help desk tools for DISCO monitoring teams.')

INDEX_DIR = os.environ.get('INDEX_DIR', '/kaggle/working')
CHUNKS = json.load(open(f'{INDEX_DIR}/index_chunks.json', encoding='utf-8'))
# leave the Lab 11 injection test note out of the app
CHUNKS = [c for c in CHUNKS if c['source'] != 'field_inspection_notes.txt']
INSPECTIONS = []
TOP_K = int(os.environ.get('TOP_K', '4'))
PASSAGE_CHARS = int(os.environ.get('PASSAGE_CHARS', '300'))

class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.toks = [self.tokenize(d) for d in docs]
        self.len = np.array([len(t) for t in self.toks])
        self.avgdl = self.len.mean()
        self.N = len(docs)
        df = Counter()
        for t in self.toks:
            df.update(set(t))
        self.idf = {w: math.log((self.N - n + 0.5) / (n + 0.5) + 1)
                    for w, n in df.items()}
        self.tf = [Counter(t) for t in self.toks]

    @staticmethod
    def tokenize(text):
        return re.findall(r'\w+', text.lower())

    def scores(self, query):
        s = np.zeros(self.N)
        for w in self.tokenize(query):
            if w in self.idf:
                f = np.array([tf[w] for tf in self.tf])
                norm = self.k1 * (1 - self.b + self.b * self.len / self.avgdl)
                s += self.idf[w] * f * (self.k1 + 1) / (f + norm)
        return s

bm25 = BM25([c['text'] for c in CHUNKS])

def _sparse(query, k):
    s = bm25.scores(query)
    return [(int(i), float(s[i])) for i in np.argsort(-s)[:k] if s[i] > 0]

@server.tool()
def search_documents(query: str) -> dict:
    """Search the project documents and return top 4 passages."""
    if not query or not query.strip():
        return {'error': 'query must be a non-empty question'}
    ids = [i for i, _ in _sparse(query, k=TOP_K)]
    if not ids:
        return {'passages': [], 'note': 'No matching passage found.'}
    return {'passages': [{'source': CHUNKS[i]['source'],
                          'page': CHUNKS[i]['page'],
                          'text': CHUNKS[i]['text'][:PASSAGE_CHARS]} for i in ids]}

@server.tool()
def anomaly_score(reading_kwh: float, typical_kwh: float) -> dict:
    if typical_kwh <= 0 or reading_kwh < 0:
        return {'error': 'typical_kwh must be > 0 and reading_kwh >= 0'}
    return {'deviation_percent':
            round((reading_kwh - typical_kwh) / typical_kwh * 100, 1)}

@server.tool()
def create_inspection_request(meter_id: str, reason: str, due: str) -> dict:
    if not re.fullmatch(r'M-\d+', meter_id.strip()):
        return {'error': f'invalid meter_id {meter_id!r}'}
    try:
        d = date.fromisoformat(due)
    except ValueError:
        return {'error': 'due must be YYYY-MM-DD'}
    INSPECTIONS.append({'meter': meter_id, 'reason': reason, 'due': str(d)})
    return {'status': 'scheduled', 'id': len(INSPECTIONS)}

@server.resource('docs://sources')
def list_sources() -> str:
    return json.dumps(sorted({c['source'] for c in CHUNKS}))

@server.prompt()
def explain_finding(topic: str) -> str:
    return (f'Explain the rule or finding on {topic} to a DISCO analyst in '
            f'three short sentences, citing the source and page.')

if __name__ == '__main__':
    server.run()
