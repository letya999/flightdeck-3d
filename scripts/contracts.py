"""Artifact contracts. A tiny schema checker plus the genre, depth and pattern registries."""
import hashlib,json,math,re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SCHEMAS=ROOT/'schemas'
LIBRARY=ROOT/'library'
_cache={}

def registry(name):
    if name not in _cache:
        _cache[name]=json.loads((LIBRARY/(name+'.json')).read_text('utf8'))
    return _cache[name]

def schema(name):
    key='schema:'+name
    if key not in _cache:
        _cache[key]=json.loads((SCHEMAS/(name+'.schema.json')).read_text('utf8'))
    return _cache[key]

def digest(data):
    return hashlib.sha256(data if isinstance(data,bytes) else data.encode()).hexdigest()

def read_json(path):
    return json.loads(Path(path).read_text('utf-8-sig'))

def _check(node,spec,where,out):
    t=spec.get('type')
    if t=='object':
        if not isinstance(node,dict):return out.append(where+' must be an object')
        for k in spec.get('required',[]):
            if k not in node or node[k] is None or (isinstance(node[k],str) and not node[k].strip()):
                out.append(where+'.'+k+' is required')
        for k,sub in spec.get('properties',{}).items():
            if k in node and node[k] is not None:_check(node[k],sub,where+'.'+k,out)
        return
    if t=='array':
        if not isinstance(node,list):return out.append(where+' must be an array')
        if len(node)<spec.get('minItems',0):out.append(where+' needs at least %d entries'%spec['minItems'])
        for i,v in enumerate(node):_check(v,spec.get('items',{}),'%s[%d]'%(where,i),out)
        return
    if t=='string':
        if not isinstance(node,str):return out.append(where+' must be a string')
        if len(node.strip())<spec.get('minLength',0):
            out.append(where+' is too short, needs %d characters of real content'%spec['minLength'])
        if 'pattern' in spec and not re.fullmatch(spec['pattern'],node):
            out.append(where+' does not match '+spec['pattern'])
    if t=='number':
        if not(type(node) in (int,float) and math.isfinite(node)):return out.append(where+' must be a number')
        if 'minimum' in spec and node<spec['minimum']:out.append(where+' below minimum')
        if 'maximum' in spec and node>spec['maximum']:out.append(where+' above maximum')
    if t=='boolean' and not isinstance(node,bool):out.append(where+' must be true or false')
    if 'enum' in spec and node not in spec['enum']:
        out.append(where+' must be one of: '+', '.join(map(str,spec['enum'])))
    if 'registry' in spec:
        known=registry(spec['registry'])
        if node not in known:
            out.append(where+' = %r is not in library/%s.json (known: %s)'%(node,spec['registry'],', '.join(sorted(known))))

def validate(data,name,where=None):
    """Return a list of human-readable problems. Empty list means the artifact is valid."""
    out=[]
    _check(data,schema(name),where or name,out)
    return out
