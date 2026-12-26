from task063_audit import *
init(pkg)
base=alpha(cached(hair['F']).crop(box));head=alpha(cached('S1:2385').crop(box))
init(target)
end=alpha(cached(hair['F']).crop(box))
change=ImageChops.subtract(ImageChops.subtract(head,end),ImageChops.subtract(head,base)).point(lambda t:255 if t>=128 else 0)
eye=ImageChops.difference(end,base).crop((305,358,476,437))
print(change.getbbox(),eye.getextrema(),sum(eye.histogram()[128:]))
face=pic(col=dark).crop(box)
c=change.getbbox();t=face.crop((380,240,560,440))
t.save(work/'inspect.png')
put(logdir/'edge.json',dict(candidate=candidate,extraBox=c,eyeMax=eye.getextrema()[1],eyeDelta128=sum(eye.histogram()[128:])))

