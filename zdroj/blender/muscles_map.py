import re
# rule list: (regex on side-less english name, app id)
R=[('Clavicular part of pectoralis major','pec_up'),('Sternocostal part of pectoralis major','pec_mid'),('Abdominal part of pectoralis major','pec_low'),('^pectoralis minor','pec_minor'),
('Clavicular part of deltoid','delt_front'),('Acromial part of deltoid','delt_side'),('Spinal part of deltoid','delt_rear'),
('Descending part of trapezius','trap_up'),('Transverse part of trapezius','trap_mid'),('Ascending part of trapezius','trap_low'),
('Long head of biceps brachii','bic_long'),('Short head of biceps brachii','bic_short'),('^brachialis','brachialis'),('coracobrachialis','coracobr'),('brachioradialis','brachiorad'),
('Long head of triceps','tri_long'),('Lateral head of triceps','tri_lat'),('Medial head of triceps','tri_med'),('anconeus','tri_med'),
('latissimus dorsi','lats'),('teres major','teres_major'),('teres minor','infra'),('infraspinatus','infra'),('supraspinatus','supra'),('subscapularis','subscap'),('rhomboid','rhomb'),
('iliocostalis|longissimus|^spinalis|multifidus|rotatores|semispinalis (cerv|thor)','erector'),('quadratus lumborum','ql'),
('rectus abdominis','abs'),('external oblique','obl_ext'),('internal oblique','obl_int'),('transversus abdominis','transv'),('serratus anterior','serratus'),
('gluteus maximus','glute_max'),('gluteus medius','glute_med'),('gluteus minimus','glute_min'),('piriformis|gemellus|obturator|quadratus femoris','hip_rot'),('tensor fasciae','tfl'),
('rectus femoris','rec_fem'),('vastus lateralis','vas_lat'),('vastus medialis','vas_med'),('vastus intermedius','vas_int'),
('Long head of biceps femoris','bf_long'),('Short head of biceps femoris','bf_short'),('semitendinosus','semiten'),('semimembranosus','semimem'),
('adductor (longus|brevis|magnus|minimus)|pectineus','adduct'),('gracilis','gracilis'),('sartorius','sartor'),('psoas major|iliacus','iliopsoas'),
('Medial head of gastrocnemius','gas_med'),('Lateral head of gastrocnemius','gas_lat'),('soleus','soleus'),('tibialis anterior|extensor (digitorum|hallucis) longus|fibularis tertius','tib_ant'),('fibularis','fibular'),('tibialis posterior|flexor (digitorum|hallucis) longus|popliteus|plantaris','calf_deep'),
('sternocleido','scm'),('levator scapulae','levator'),('scalenus|splenius|semispinalis capitis|longissimus capitis|suboccip|capitis','neck'),
('flexor (carpi|digitorum superf|digitorum prof|pollicis longus)|palmaris longus|pronator','fore_flex'),('extensor (carpi|digitorum$|digitorum \\(|digiti|pollicis|indicis)|abductor pollicis longus|supinator','fore_ext')]
def side(n):
    return 'L' if re.search(r'\bleft\b',n,re.I) else 'R' if re.search(r'\bright\b',n,re.I) else 'M'
def base(n): return re.sub(r'\s+',' ',re.sub(r'\b(left|right)\b\s*','',n,flags=re.I)).strip()
FOOT=re.compile('foot|hallucis brev|digitorum brev|adductor hallucis|abductor hall')
def mid(n,layer):
    if layer=='skeleton': return 'bone'
    b=base(n)
    if re.search('fascia$|tract|tendon|Linea|retinac',b): return 'fascia'
    if not FOOT.search(b):
        for r,i in R:
            if re.search(r,b,re.I): return i
    return 'other'
