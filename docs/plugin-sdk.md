# Trusted plugin SDK v1 / 受信任实验插件接口

This first SDK is intentionally small. It runs **reviewed, explicitly registered local Python code** in the current process, not arbitrary code downloaded from the internet. It is not a sandbox, signature verifier or mathematical proof checker.

## Contract

`PluginManifest` has a stable `FA-AREA-NNNN` ID, semantic revision, bilingual title, description, mechanism and parameter label, a finite grid of unique values, recorded default, evidence class (`exact-model`, `sampled`, `bounded-search`), license and SDK version. `Plugin(manifest, evaluate)` wraps a callable mapping one allowed numeric value to the established result fields: `status`, `metric`, `explanation`, `series`. A result includes paired finite numeric x/y arrays; canonical JSON output also includes ID and parameter. `PluginRegistry(reserved=REGISTRY)` protects builtin IDs. `verify` evaluates every configured input twice and compares immutable JSON snapshots. It detects some non-determinism in the same environment; it neither proves mathematical truth nor guarantees reproducibility across machines.

中文：清单须包含稳定编号、版本、双语说明、参数网格及默认值、证据分类和许可证。注册时检查清单；运行时检查状态、有限指标、说明和成对序列。重复运行对照仅验证同环境的结果一致性。未经审查的代码不得注册或执行。

## Example

```sh
python -m examples.plugin_demo
python -m unittest discover -s tests -p 'test_plugins.py' -v
```

See `examples/plugin_demo.py` for the scalar amplification recurrence and its three analytic status cases. This example is separate from the original 8 reference experiments, 2 live dynamical-system labs and 21 graph nodes. Automatic catalog insertion, per-plugin data provenance and isolation are later work. A proposed public experiment must also provide a mathematical derivation, bilingual explanations, tests and human review.
