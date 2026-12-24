import sys,json,pathlib,re,os
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'kanz'));from shots import SHOTS
O=R/'output';END=178.86;f=lambda t:f'{int(t//60)}:{t%60:04.1f}'
use={}
for n,(t,k,s,o) in enumerate(SHOTS):use.setdefault(s,[]).append((t,SHOTS[n+1][0] if n+1<len(SHOTS) else END))
D={'14953_qasr':'القصر المهجور: درج، سواري، وزليج أخضر مهرس -> "يوليوز 2025... قصر مهجور قريب من بني ملال"',
'14951_bennasnas':'بن نسناس كيحفر حدا الزليج وفيدو آلة -> "اليوتيوبر المغربي بن نسناس" و "نشر فيديو"',
'14956_hespress_chikaya':'سكرين Hespress: عائلة "قايد" تلاحق "بنسناس" قضائيا -> "العائلة مولات القصر دارت بيه شكاية"',
'14958_qanun_jinai':'غلاف كتاب القانون الجنائي المغربي -> "الفصل 528 ديال القانون الجنائي"',
'14960_jarida_rasmiya':'الجريدة الرسمية عدد 7415، القانون 33.22 -> "القانون الجديد ديال حماية التراث، رقم 33.22"',
'14961_wizarat_taqafa':'لوغو وزارة الشباب والثقافة والتواصل، قطاع الثقافة -> "الإدارة ديال التراث"',
'14957_wizarat_adl':'لوغو وزارة العدل -> "ولا عند المحكمة"',
'14965_rhamna_khabar':'سكرين العربية المغرب: توقيف ستة أشخاص بالرحامنة -> "ماشي غير كلام. ف فبراير 2025"',
'14963_amn':'جوج عناصر بالزي الرسمي (الدرك) -> "الدرك ف الرحامنة شدو ستة"',
'14967_niyaba':'مقر رئاسة النيابة العامة -> "والنيابة العامة قالت"'}
nm={p.stem:p.name for p in (R/'assets/my_images').iterdir()}
(O/'my_images.txt').write_text('الصور ديال المالك (assets/my_images)\n\n'+'\n'.join(f'- {nm[k]}: {v}\n  التوقيت: '+' | '.join(f'{f(a)}-{f(b)}' for a,b in use.get(k,[])) for k,v in D.items())+'\n')
src=json.load(open(R/'assets/footage/sources.json'));L=['CREDITS - kanz.mp4','','== الصور من عند المالك ==']+[f'- {nm[k]}: من عند المالك' for k in D]+['- لوغو وشخصية "دكتور علاش": من عند المالك (aminemekaoui32-maker/dr3lach-assets). الكتابة ديال اللوغو تبدلات لـ Filson Pro Arabic.','','== لقطات وصور من Pixabay (Pixabay Content License: https://pixabay.com/service/license-summary/) ==']
for k,v in src.items():
    if k in use:L.append(f"- {v['file']} | {v['page']} | الكاتب: {v['author']} | {v['license']} | "+', '.join(f(a) for a,_ in use[k]))
L+=['','== الموسيقى ==','- "Stay the Course" Kevin MacLeod (incompetech.com)','  Licensed under Creative Commons: By Attribution 4.0 License','  http://creativecommons.org/licenses/by/4.0/','  الرابط: https://incompetech.com/music/royalty-free/index.html?isrc=&Search=Stay+the+Course','  ضروري تحط هاد 3 سطور فالوصف ديال الفيديو (شرط ديال CC-BY).','','== المؤثرات الصوتية ==']+[f'- {p.name}: مصاوب بالكود (kanz/scripts/sfx_mix.py)، بلا حقوق' for p in sorted((R/'assets/sfx').glob('*.wav'))]
L+=['','== الصوت ==','- Google Gemini TTS (gemini-3.8-flash-tts)، الصوت: Mako (en-us-mako)','','== الخطوط (من عند المالك، نسخ Trial) ==','- Filson Pro Arabic Trial Black/Bold، CoFo Sans Pro Arabic Trial Bold، Changa ExtraBold','  Filson و CoFo نسخ تجريبية: خاص الرخصة قبل الاستعمال التجاري.']
(O/'credits.txt').write_text('\n'.join(L)+'\n')
(O/'transcription.txt').write_text((R/'kanz/script.txt').read_text().strip()+'\n\n\n----- بالتوقيت -----\n'+'\n'.join(f"[{f(p['start'])} - {f(p['end'])}] {p['text']}" for p in json.load(open(O/'timeline.json'))['phrases'])+'\n')
unused=[k for k in src if k not in use]
for k in unused:(R/'assets/footage'/src[k]['file']).unlink(missing_ok=True);src.pop(k)
json.dump(src,open(R/'assets/footage/sources.json','w'),ensure_ascii=False,indent=1);print('unused removed',unused)
