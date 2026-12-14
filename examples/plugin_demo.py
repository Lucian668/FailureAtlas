"""Trusted SDK example: explicit stability classification for a scalar recurrence."""
from failureatlas.plugins import Plugin, PluginManifest, PluginRegistry
from failureatlas.experiments import REGISTRY, outcome

manifest = PluginManifest(
    id='FA-DEMO-0001',revision='1.0.0',title_en='Scalar amplification',title_zh='标量误差放大',
    description_en='Explore the recurrence e(k+1)=q e(k).',description_zh='探索递推误差每步乘以因子的变化。',
    mechanism_en='The magnitude of q determines asymptotic stability.',mechanism_zh='放大因子的绝对值决定渐近稳定性。',
    parameter='Amplification q',parameter_zh='放大因子 q',values=(-1.2,-1.,-.5,0.,.5,1.,1.2),default=.5,evidence='exact-model')


def evaluate(q):
    k=list(range(21))
    return outcome('reliable' if abs(q)<1 else 'failure' if abs(q)>1 else 'boundary',abs(q),
                   'The magnitude of the amplification factor is '+str(abs(q)),('Error',k,[q**i for i in k]))


plugin=Plugin(manifest,evaluate)
if __name__=='__main__':
    registry=PluginRegistry(reserved=REGISTRY)
    registry.register(plugin)
    print(registry.verify(manifest.id))
