"""Explicit, trusted experiment SDK v1. No entry-point discovery or sandboxing.

Plugins are reviewed local Python callables. Validation checks the data contract,
not mathematical truth or safety of arbitrary code. Never execute untrusted plugins.
"""
from dataclasses import dataclass
from math import isfinite
from typing import Callable
import json
import re

SDK_VERSION = '1.0.0'


def _number(value):
    try:
        return type(value) in (int, float) and isfinite(value)
    except OverflowError:
        return False


def _text(value):
    return isinstance(value, str) and bool(value.strip())


@dataclass(frozen=True)
class PluginManifest:
    id: str
    revision: str
    title_en: str
    title_zh: str
    description_en: str
    description_zh: str
    mechanism_en: str
    mechanism_zh: str
    parameter: str
    parameter_zh: str
    values: tuple[float, ...]
    default: float
    evidence: str
    license: str = 'Apache-2.0'
    sdk: str = SDK_VERSION

    def validate(self):
        if not isinstance(self.id, str) or not re.fullmatch(r'FA-[A-Z]+-[0-9]{4}', self.id):
            raise ValueError('Invalid stable experiment identifier')
        if self.sdk != SDK_VERSION or not isinstance(self.revision, str) or not re.fullmatch(r'\d+\.\d+\.\d+', self.revision):
            raise ValueError('Unsupported SDK or invalid revision')
        for key in ('title_en','title_zh','description_en','description_zh','mechanism_en','mechanism_zh','parameter','parameter_zh','license'):
            if not _text(getattr(self, key)):
                raise ValueError('Missing field: '+key)
        if not isinstance(self.values, tuple) or not 1 <= len(self.values) <= 1000 or not all(map(_number, self.values)) or len(set(self.values)) != len(self.values):
            raise ValueError('Use 1–1000 unique finite parameter values in a tuple')
        if not _number(self.default) or self.default not in self.values:
            raise ValueError('Default must be a recorded parameter')
        if self.evidence not in ('exact-model','sampled','bounded-search'):
            raise ValueError('Declare an evidence class')


@dataclass(frozen=True)
class Plugin:
    manifest: PluginManifest
    evaluate: Callable[[float], dict]

    def run(self, value):
        self.manifest.validate()
        if not _number(value) or value not in self.manifest.values:
            raise ValueError('Unknown parameter value')
        result = self.evaluate(value)
        if not isinstance(result, dict) or set(result) != {'status','metric','explanation','series'}:
            raise ValueError('Evaluator must return the canonical result fields')
        if result['status'] not in ('reliable','boundary','failure') or not _number(result['metric']) or not _text(result['explanation']):
            raise ValueError('Invalid result status, metric or explanation')
        series = result['series']
        if not isinstance(series,list) or not 1 <= len(series) <= 20:
            raise ValueError('Require 1–20 series')
        for item in series:
            if not isinstance(item,dict) or set(item) != {'name','x','y'} or not _text(item['name']):
                raise ValueError('Invalid series metadata')
            x,y = item['x'],item['y']
            if not isinstance(x,list) or not isinstance(y,list) or not 1 <= len(x) == len(y) <= 10000 or not all(map(_number,x+y)):
                raise ValueError('Require paired finite series data')
        # JSON round-trip prevents shared references from invalidating prior output.
        return json.loads(json.dumps({'id':self.manifest.id,'parameter':value,**result},allow_nan=False))


class PluginRegistry:
    """Explicit registration; built-in IDs can be reserved by the host."""
    def __init__(self, reserved=()):
        self._reserved = set(reserved)
        self._plugins = {}

    def register(self, plugin):
        if not isinstance(plugin,Plugin) or not callable(plugin.evaluate):
            raise ValueError('Register a Plugin with a local callable')
        plugin.manifest.validate()
        key=plugin.manifest.id
        if key in self._reserved or key in self._plugins:
            raise ValueError('Duplicate or reserved ID: '+key)
        self._plugins[key]=plugin

    def run(self, key, value):
        return self._plugins[key].run(value)

    def verify(self, key):
        """Compare two complete runs in the same environment; not a proof."""
        plugin=self._plugins[key]
        for value in plugin.manifest.values:
            if plugin.run(value) != plugin.run(value):
                raise ValueError('Non-reproducible result at '+str(value))
        return {'id':key,'revision':plugin.manifest.revision,'configurations':len(plugin.manifest.values),'same_environment_reproducible':True}
