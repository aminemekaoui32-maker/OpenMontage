"""output/my_images.txt, credits.txt, transcription.txt - generated from the shot list so they always match the cut."""
import json,pathlib,sys
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'sante'));from shots import SHOTS,END,PH
O=R/'output';tc=lambda t:f'{int(t//60)}:{t%60:04.1f}'
E=[s[0] for s in SHOTS]+[END]
def says(a,b):return ' '.join(p['text'] for p in PH if p['start']<b-.1 and p['end']>a+.3)
DESC={'15019_king_council':'الملك محمد السادس فالمجلس الوزاري','15020_meeting':'اجتماع ديال الوزارة','15021_minister_podium':'وزير الصحة يونس بجيجو كيهضر فالمنصة (صورة ديال جريدة الصباح)','15022_meeting_regions':'اجتماع الوزير مع المسؤولين','15023_minister_parliament_a':'الوزير فاجتماع فالبرلمان','15024_minister_parliament_b':'الوزير فالبرلمان كيقرا','15025_minister_graphic':'الوزير مع لوغو الوزارة','15026_ministry_building':'واجهة مقر الوزارة','15027_visit_equipment':'زيارة ديال سبيطار فيه تجهيزات جداد','15028_visit_bed':'زيارة ديال غرفة فسبيطار جديد','15029_news_47':'سكرين ديال خبر "47 إجراء"','15030_ministry_logo':'لوغو الوزارة','15033_tower_wide':'تصميم ديال البرج، منظر واسع','15034_tower':'تصميم ديال البرج من قريب','15035_urgences_medicales':'المستعجلات الطبية (الوجوه مضببين)','15036_urgences_chirurgicales':'المستعجلات الجراحية (الوجوه مضببين)','15037_smur':'أمبولانس SMUR / SAMU 04','15038_centre_sante':'مركز صحي','15039_construction_a':'ورش بناء ديال سبيطار','15040_construction_b':'ورش بناء ديال سبيطار فيه رافعة'}
AI='15030 15033 15034 15037 15039 15040'.split()
use={}
for n,(t,k,src,o) in enumerate(SHOTS):use.setdefault(src,[]).append((t,E[n+1]))
L=['الصور ديال المالك: شنو فيهم، وفين كيجيو فالفيديو','']
for p in sorted((R/'assets/my_images/original').iterdir()):
    s=p.stem;m='تكبير بـ Real-ESRGAN' if s[:5] in AI else ('الحجم الأصلي' if s[:5]=='15038' else 'تكبير عادي (Lanczos + unsharp خفيف)')
    L+=[f'{p.name}',f'  شنو فيها: {DESC[s]}',f'  الجودة: {m}']+[f'  {tc(a)} - {tc(b)}: {says(a,b)}' for a,b in use.get(s,[])]+([] if s in use else ['  ما تستعملاتش'])+['']
(O/'my_images.txt').write_text('\n'.join(L))
src=json.load(open(R/'assets/footage/sources.json'));L=['CREDITS','','الصور ديال القناة: assets/my_images (20 صورة) - من عند المالك','اللوغو والشخصية: dr3lach-assets - من عند المالك','الصوت: Gemini TTS (gemini-3.8-flash-tts)، صوت Mako','الخط: Changa - من عند المالك','','== لقطات Pixabay ==']
for k in sorted(k for k in use if k in src):
    s=src[k];L+=[f"{s['file']} | {s['page']} | {s['author']} | {s['license']} | "+', '.join(tc(a) for a,_ in use[k])]
L+=['','== الموسيقى (ضروري تحط هاد السطور فالوصف ديال الفيديو) ==','"Immersed" Kevin MacLeod (incompetech.com)','Licensed under Creative Commons: By Attribution 4.0 License','http://creativecommons.org/licenses/by/4.0/','','== المؤثرات الصوتية ==','machine_off, pop, tick, shock, notification, whoosh: مصاوبين بالكود (sante/scripts/sfx_mix.py)، ما فيهم حتى حقوق ديال شي واحد']
(O/'credits.txt').write_text('\n'.join(L)+'\n')
(O/'transcription.txt').write_text('\n'.join(f"[{tc(p['start'])} - {tc(p['end'])}] {p['text']}" for p in PH)+'\n')
print('unused owner images:',[p.stem for p in (R/'assets/my_images/original').iterdir() if p.stem not in use],'pixabay used',sum(k in src for k in use))
