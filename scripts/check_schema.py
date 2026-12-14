"""Validate the generated experiment records against the external JSON Schema."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
root=Path(__file__).resolve().parents[1]
result=json.loads((root/'schemas/result.schema.json').read_text())
experiment=json.loads((root/'schemas/experiment.schema.json').read_text())
registry=Registry().with_resource('result.schema.json',Resource.from_contents(result))
validator=Draft202012Validator(experiment,registry=registry)
atlas=json.loads((root/'website/assets/atlas.json').read_text())
for e in atlas['experiments']:validator.validate(e)
print(f"Validated {len(atlas['experiments'])} experiment records and all nested results.")

# Research proposals: structural schema, then stricter ordered-sweep runtime validation.
import sys
sys.path.insert(0,str(root))
from failureatlas.research import DEFAULTS, proposal, validate
research=json.loads((root/'schemas/research-proposal.schema.json').read_text())
Draft202012Validator.check_schema(research)
for template in DEFAULTS:
    p=proposal(template); Draft202012Validator(research).validate(p); validate(p)
print(f'Validated all {len(DEFAULTS)} research proposal templates.')
