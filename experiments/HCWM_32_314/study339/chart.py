"""Plot the precommitted event windows from the two cells without an alternative."""
def plot(frame,out):
    curve = frame.groupby(['cell','event','end'])[['three','two']].mean()
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 690" role="img">',
         '<title>Purchases of test A before and after recovery, with no alternate test</title>',
         '<rect width="1040" height="690" rx="10" fill="#fcfbf8"/>',
         '<g font-family="Arial,sans-serif" fill="#183340">']
    def label(x,y,txt,size=15,align='start',weight=400):
        s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                 f'text-anchor="{align}">{txt}</text>')
    def path(d,color,width):
        s.append(f'<path d="{d}" stroke="{color}" stroke-width="{width}" '
                 'stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
    label(32,43,'How often did the agent pay for test A?',26,weight=700)
    label(32,74,'B never bypassed the sensor in these trials. Each point averages a block of 32 decisions.')
    styles = [('three','3.39','#006c68'),('two','3.38','#b44b15')]
    for i,(_,text,color) in enumerate(styles):
        x = 767+120*i
        path(f'M{x} 36 h35',color,4)
        label(x+45,42,text,17,weight=700)
    for i,(cell,header) in enumerate([('repeat_alone','Ordinary repeat'),('sham_alone','Matched sham')]):
        y = 143+249*i
        for j,(event,name) in enumerate([('failure','A fails'),('restoration','A returns')]):
            x = 80+489*j
            label(x,y-19,header+'  /  '+name,18,weight=700)
            block = curve.loc[(cell,event)]
            for k in range(5):
                pos = y+180-45*k
                path(f'M{x} {pos} h410','#d6dddf',1)
                label(x-12,pos+5,f'{25*k}%',14,'end')
            for field,_,color in styles:
                pts = [f'{x+410*t/512:.1f},{y+180*(1-v):.1f}' for t,v in block[field].items()]
                path('M'+' L'.join(pts),color,3.6)
            for k in range(5):
                label(x+410*k/4,y+202,str(128*k),14,'middle')
    label(520,632,'Decisions since the hidden change',17,'middle',700)
    label(520,662,'Forty saved models, each evaluated over 64 matched lifetimes. The two panels in each row use different time origins.',14,'middle')
    s.append('</g></svg>')
    (out/'choices.svg').write_text('\n'.join(s)+'\n')
