import glob,json,random
frame=[f for f in sorted(glob.glob('/app/posted/x/done/20261207T*-reply-*.json')) if (json.load(open(f)).get('result') or {}).get('confirmed')]
s=random.Random(20261208).sample(frame,12)
print(len(frame)); print('\n'.join(s))
