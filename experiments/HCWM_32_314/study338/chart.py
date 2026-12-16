"""A deterministic plot of decision frequencies relative to hidden changes."""
from .design import PERIODS


def plot(frame,out):
    means = frame.groupby(['period','end'])[['port_a','port_b','check']].mean()
    means['skip'] = 1-means.check
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1130 397" role="img">',
         '<title>Choices during the first 512 decisions of each hidden condition</title>',
         '<rect width="1130" height="397" rx="12" fill="#fcfbf7"/>',
         '<g font-family="Arial, sans-serif" fill="#152b41">']
    def label(x,y,content,size=15,anchor='start',bold=False):
        weight = 700 if bold else 400
        s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                 f'text-anchor="{anchor}">{content}</text>')
    def path(d,color,width):
        s.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
                 'stroke-linecap="round" stroke-linejoin="round"/>')
    label(32,39,'Which test did the agent buy?',24,bold=True)
    styles = [('port_a','Test A','#0067ac'),('port_b','Test B','#c74613'),('skip','Skip','#087954')]
    for i,(_,name,col) in enumerate(styles):
        x = 762+114*i
        path(f'M{x} 32 h24',col,4)
        label(x+34,38,name,16,bold=True)
    label(32,68,'Each point averages 32 decisions across 40 models and 64 lifetimes per model.')
    for i,period in enumerate(PERIODS):
        block = means.loc[period].sort_index()
        x = 73+264*i
        caption = ['A at start','B available','Neither useful','A restored'][i]
        label(x+110,109,caption,17,'middle',True)
        for k in range(5):
            y = 314-46*k
            path(f'M{x} {y} h220','#d4dce0',1)
            if i==0:
                label(x-12,y+5,f'{25*k}%',14,'end')
        for field,_,color in styles:
            points = [f'{x+220*end/512:.2f},{314-184*v:.2f}' for end,v in block[field].items()]
            path('M'+' L'.join(points),color,3.5)
        for k in (0,256,512):
            label(x+220*k/512,338,str(k),14,'middle')
    label(565,376,'Decisions since the condition began. The two middle conditions occurred in either order.',
          16,'middle')
    s.append('</g></svg>')
    (out/'choices.svg').write_text('\n'.join(s)+'\n')
