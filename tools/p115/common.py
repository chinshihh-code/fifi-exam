ITEMS = []
NAME = {'A': '115上翰林社會2上A卷', 'B': '115上翰林社會2上B卷', 'J': '115上金安社會2上A卷'}
def P(k, v, label, c, q, o, a, e, ctx='', fig='', img=''):
    assert len(o) == 4 and 0 <= a < 4, (k, v, label)
    ITEMS.append(dict(src=f'{NAME[k]} 卷{v} {label}', c=c, q=q, o=o, a=a, e=e, ctx=ctx, fig=fig, img=img))
