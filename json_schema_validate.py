#!/usr/bin/env python3
"""Minimal JSON Schema validator from scratch."""
import sys,json,re

def validate(data, schema, path="$"):
    errors = []
    t = schema.get("type")
    if t:
        type_map = {"string":str,"number":(int,float),"integer":int,"boolean":bool,"array":list,"object":dict,"null":type(None)}
        if t in type_map and not isinstance(data, type_map[t]):
            errors.append(f"{path}: expected {t}, got {type(data).__name__}")
            return errors
    if "enum" in schema and data not in schema["enum"]:
        errors.append(f"{path}: {data!r} not in {schema['enum']}")
    if isinstance(data,str):
        if "minLength" in schema and len(data)<schema["minLength"]:
            errors.append(f"{path}: too short ({len(data)}<{schema['minLength']})")
        if "maxLength" in schema and len(data)>schema["maxLength"]:
            errors.append(f"{path}: too long")
        if "pattern" in schema and not re.search(schema["pattern"],data):
            errors.append(f"{path}: doesn't match pattern")
    if isinstance(data,(int,float)) and not isinstance(data,bool):
        if "minimum" in schema and data<schema["minimum"]:
            errors.append(f"{path}: {data}<{schema['minimum']}")
        if "maximum" in schema and data>schema["maximum"]:
            errors.append(f"{path}: {data}>{schema['maximum']}")
    if isinstance(data,list):
        if "minItems" in schema and len(data)<schema["minItems"]:
            errors.append(f"{path}: too few items")
        if "items" in schema:
            for i,item in enumerate(data):
                errors.extend(validate(item, schema["items"], f"{path}[{i}]"))
    if isinstance(data,dict):
        for prop in schema.get("required",[]):
            if prop not in data: errors.append(f"{path}: missing required '{prop}'")
        props = schema.get("properties",{})
        for k,v in data.items():
            if k in props: errors.extend(validate(v, props[k], f"{path}.{k}"))
    return errors

def main():
    if "--demo" in sys.argv:
        schema = {"type":"object","required":["name","age"],"properties":{"name":{"type":"string","minLength":1},"age":{"type":"integer","minimum":0,"maximum":150},"email":{"type":"string","pattern":"@"}}}
        tests = [{"name":"Alice","age":30,"email":"a@b.com"},{"name":"","age":-1},{"age":"old"},{}]
        for t in tests:
            errs = validate(t, schema)
            print(f"{json.dumps(t)}: {'✓ valid' if not errs else '✗ '+'; '.join(errs)}")
    else:
        d = json.loads(sys.stdin.read())
        errs = validate(d["data"], d["schema"])
        if errs:
            for e in errs: print(f"✗ {e}")
        else: print("✓ valid")
if __name__=="__main__": main()
