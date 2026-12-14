import math
import unittest
from dataclasses import replace
from examples.plugin_demo import plugin
from failureatlas.plugins import Plugin, PluginRegistry
from failureatlas.experiments import REGISTRY


class PluginTests(unittest.TestCase):
    def test_verified_demo(self):
        r=PluginRegistry(REGISTRY);r.register(plugin)
        self.assertEqual(r.verify(plugin.manifest.id)['configurations'],7)
        self.assertEqual(r.run(plugin.manifest.id,.5)['status'],'reliable')
        self.assertEqual(r.run(plugin.manifest.id,1.)['status'],'boundary')
        self.assertEqual(r.run(plugin.manifest.id,-1.2)['status'],'failure')

    def test_duplicate_and_reserved(self):
        r=PluginRegistry(REGISTRY);r.register(plugin)
        with self.assertRaises(ValueError):r.register(plugin)
        with self.assertRaises(ValueError):r.register(Plugin(replace(plugin.manifest,id='FA-NUM-0001'),plugin.evaluate))

    def test_invalid_manifest(self):
        for changes in ({'sdk':'2.0.0'},{'title_zh':''},{'default':4},{'values':(True,)},{'values':(1.,1.)},{'values':(math.nan,)},{'evidence':'unknown'}):
            with self.subTest(changes=changes),self.assertRaises(ValueError):replace(plugin.manifest,**changes).validate()

    def test_invalid_parameter(self):
        for v in (True,.1,math.inf):
            with self.assertRaises(ValueError):plugin.run(v)

    def test_invalid_result(self):
        result=plugin.evaluate(.5)
        for changes in ({'metric':math.nan},{'metric':True},{'status':'certified'},{'explanation':''},{'series':[{'name':'broken','x':[1.],'y':[]}]},{'series':[{'name':'bad','x':[1.],'y':[math.inf]}]}):
            with self.subTest(changes=changes),self.assertRaises(ValueError):Plugin(plugin.manifest,lambda _:dict(result,**changes)).run(.5)

    def test_nondeterminism(self):
        counter=iter(range(100))
        def evaluate(q):return dict(plugin.evaluate(q),metric=next(counter))
        r=PluginRegistry();r.register(Plugin(plugin.manifest,evaluate))
        with self.assertRaisesRegex(ValueError,'Non-reproducible'):r.verify(plugin.manifest.id)

    def test_result_is_snapshot(self):
        raw=plugin.evaluate(.5);p=Plugin(plugin.manifest,lambda _:raw);a=p.run(.5)
        raw['series'][0]['x'][0]=50
        self.assertEqual(a['series'][0]['x'][0],0)
