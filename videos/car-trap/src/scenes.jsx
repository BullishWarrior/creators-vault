import React from 'react';
import {C, useT, ramp, Pop, T, Card, Tag, Count, Head, Person, Car, Lot, Office, Flat, Bubble, Row, Mark, money} from './kit.jsx';

export const Hook = ({c}) => { const t = useT(); return <>
  <Lot/>
  <Car x={ramp(t, c(5), c(6), 1300, 1900)} y={760} s={1.25}/>
  <Person x={420} y={790} mood={t<c(2)?'happy':t<c(5)?'shock':'happy'}/>
  <Pop at={0.2} until={c(1)} x={420} y={230}><Tag label="meet" value="MARCUS" w={460}/></Pop>
  <Pop at={c(1)} until={c(6)} x={840} y={340}><Tag label="Price sticker" value="$19,000" w={480}/></Pop>
  <Pop at={c(2)+2} until={c(6)} x={1420} y={340}><Card w={560} h={190} fill={C.red}/><T y={-33} size={38} fill="#fff">What he will pay</T><Count at={c(2)+2} dur={2} from={19000} to={31193} y={55} size={82} w={900} fill="#fff"/></Pop>
  <Pop at={c(3)} until={c(4)} x={960} y={560}><Bubble lines={['No lies about the price.']} w={680}/></Pop>
  <Pop at={c(4)} until={c(5)} x={960} y={560}><Bubble lines={['Nobody forced him.']} w={620}/></Pop>
  <Pop at={c(5)} until={c(6)} x={460} y={210}><Bubble lines={['I won!']} w={300}/></Pop>
  <Pop at={c(6)} x={1100} y={380}><Card w={900} h={300} fill={C.ink}/><T y={-40} size={60} fill="#fff">Where did the other</T><T y={80} size={110} w={900} fill={C.yellow}>$12,193 go?</T></Pop>
</>; };

export const Arrive = ({c}) => { const t = useT(); return <>
  <Lot/>
  <Pop at={0.1} until={c(3)} x={360} y={140}><Tag label="DAY" value="SATURDAY" w={480} h={170}/></Pop>
  {t < c(4) ? <>
    <Car x={1250} y={790} color={C.grey} s={1.1}/>
    {[0,1,2].map(i => <circle key={i} cx={1520+Math.sin(t*2+i)*30} cy={660-((t*90+i*90)%270)} r={40+i*8} fill="#6b7280" opacity={0.55}/>)}
    <Person x={520} y={820} mood="sad"/>
  </> : <>
    <Car x={1150} y={790} s={1.25}/>
    <Person x={ramp(t, c(4), c(4)+1.5, 150, 430)} y={820} mood="happy"/>
    {t >= c(6) && <Person kind="dale" x={ramp(t, c(6), c(6)+1.2, 2100, 1660)} y={820} mood="smug" talk={t>=c(7)}/>}
  </>}
  <Pop at={c(1)+1.5} until={c(3)} x={1150} y={330}><Tag label="Work starts" value="MONDAY" color={C.red}/></Pop>
  <Pop at={c(2)} until={c(3)} x={960} y={520}><Bubble lines={['Needs a car TODAY','= weak position']} w={620} tail="left"/></Pop>
  <Pop at={c(3)} until={c(5)} x={960} y={250}><Tag label="Down payment saved" value="$1,000" color={C.green}/></Pop>
  <Pop at={c(5)} x={1130} y={480} r={-6}><Tag label="Sticker" value="$19,000" w={400} h={170} fill={C.yellow}/></Pop>
  <Pop at={c(7)} x={1330} y={180}><Bubble lines={['What monthly payment','are you looking for?']} w={680} tail="right"/></Pop>
</>; };

export const Question = ({c}) => { const t = useT(); const months = t<c(6)?48:Math.round(ramp(t,c(6),c(6)+3,48,72)); return <>
  <Flat fill="#2e3a59"/>
  {t < c(5) ? <>
    <Person x={430} y={830} mood={t<c(3)?'happy':'neutral'} talk={t>=c(2) && t<c(3)}/>
    <Person kind="dale" x={1500} y={830} mood="smug"/>
    <Pop at={c(1)} until={c(2)} x={960} y={330}><Card w={1100} h={230} fill={C.red}/><T y={-18} size={62} fill="#fff">The most expensive question</T><T y={70} size={62} fill="#fff">in the building</T></Pop>
    <Pop at={c(2)} until={c(3)} x={620} y={240}><Bubble lines={['Around $420?']} w={520}/></Pop>
    {['Car price','Interest rate','Everything else'].map((l,i) => <Pop key={l} at={c(3)+1.6+i*1.1} until={c(4)} x={960} y={300+i*140}><Row label={l} value="hidden" color={C.grey} w={640}/></Pop>)}
    <Pop at={c(4)} x={960} y={430}><Tag label="The only number he has to hit" value="$420 / mo" w={760} h={230}/></Pop>
  </> : <>
    <Head text="The hidden dial: TIME" at={c(5)} color={C.red}/>
    <Pop at={c(5)} x={960} y={620}>
      <circle r={300} fill={C.paper} stroke={C.ink} strokeWidth={12}/>
      <line x1={0} y1={0} x2={0} y2={-235} stroke={C.red} strokeWidth={24} strokeLinecap="round" transform={`rotate(${(months-60)*9})`}/>
      <circle r={36} fill={C.ink}/>
      <T y={150} size={100} w={900}>{months}</T><T y={215} size={44} fill={C.grey}>months</T>
    </Pop>
    <Pop at={c(6)+1} x={360} y={600}><Tag label="Monthly payment" value="shrinks" color={C.green} w={480}/></Pop>
    <Pop at={c(6)+3} x={1560} y={600}><Tag label="Total you pay" value="grows" color={C.red} w={480}/></Pop>
  </>}
</>; };

export const OfficeScene = ({c}) => { const t = useT(); return <>
  <Office/>
  <Person x={420} y={800} mood="sad"/>
  <rect x={640} y={720} width={900} height={50} rx={14} fill="#6f4e37" stroke={C.ink} strokeWidth={8}/>
  <Person kind="fin" x={1650} y={800} mood="happy"/>
  <Head text="THE FINANCE OFFICE" at={0.2}/>
  <Pop at={c(1)} until={c(4)} x={960} y={360}><Bubble lines={t<c(2)?['Where dealers make','serious money']:t<c(3)?['The car is sold.']:['Now sell everything','AROUND the car']} w={700} tail="right"/></Pop>
  <Pop at={c(5)} until={c(7)} x={980} y={330}><Row label="Sales tax (government)" value="$1,330"/></Pop>
  <Pop at={c(6)} until={c(7)} x={980} y={460}><Row label="Documentation fee (dealer)" value="$599" color={C.red}/></Pop>
  <Pop at={c(7)} x={980} y={450}><Card w={640} h={380} fill={C.ink}/><T y={-50} size={80} w={900} fill={C.yellow}>THE MENU</T><T y={50} size={44} fill="#fff">"Protect your purchase"</T></Pop>
</>; };

export const Addons = ({c}) => { const t = useT(); const items=[['Extended warranty','$2,400'],['Gap coverage','$895'],['Paint & fabric protection','$799'],['Window etching','$299']]; return <>
  <Flat fill="#f4d9a6"/>
  <Head text="THE ADD-ON MENU" at={0.1}/>
  <Person x={260} y={830} mood={t<c(6)?'neutral':'shock'} s={0.95}/>
  <Person kind="fin" x={1670} y={830} mood="smug" s={0.95}/>
  {t < c(9) && items.map((it,i) => <Pop key={i} at={c(i)} x={960} y={290+i*125}><Row label={it[0]} value={it[1]}/></Pop>)}
  <Pop at={c(4)} until={c(5)} x={960} y={860}><Bubble lines={['"Only a few dollars a month!"']} w={820} tail="right"/></Pop>
  <Pop at={c(5)} until={c(9)} x={960} y={850}><Row label="ADD-ONS TOTAL" value="$4,393" color={C.red}/></Pop>
  <Pop at={c(7)} until={c(9)} x={960} y={990}><Card w={900} h={100} fill={C.red}/><T y={17} size={48} fill="#fff">{t<c(8)?'Not paid in cash...':'Added to the loan. Interest for 6 years.'}</T></Pop>
  <Pop at={c(9)} x={960} y={430}><Card w={940} h={440}/><T y={-130} size={56} w={900}>Gap coverage</T>
    <T y={-40} size={46}>Matters if you owe more than</T><T y={20} size={46}>the car is worth.</T>
    {t>=c(11) && <><T y={110} size={46} fill={C.green}>Price it at your insurer or credit union.</T><T y={180} size={52} w={900} fill={C.red}>You can say NO.</T></>}</Pop>
</>; };

export const Rate = ({c}) => { const t = useT(); return <>
  <Flat fill="#cfe0ff"/>
  <Head text="THE RATE MARKUP" at={0.1} color={C.blue}/>
  <Pop at={c(1)} until={c(3)} x={960} y={420}><Tag label="Offered to Marcus" value="7.4% APR" w={700} h={260}/></Pop>
  {t < c(3) && <Person x={960} y={880} s={0.8} mood="neutral"/>}
  {t >= c(3) && <>
    {[['LENDER',330],['DEALER',960],['MARCUS',1590]].map(([l,x],i) => <Pop key={l} at={c(3)+i*0.5} x={x} y={350}><Card w={380} h={160} fill={C.ink}/><T y={20} size={56} fill="#fff">{l}</T></Pop>)}
    <path d="M540 350 L750 350 M1170 350 L1380 350" stroke={C.ink} strokeWidth={14} strokeDasharray="30 18" strokeDashoffset={-t*60}/>
    <Person kind="dale" x={960} y={930} s={0.6} mood="smug"/>
    <Person x={1590} y={930} s={0.6} mood={t<c(8)?'neutral':'sad'}/>
  </>}
  <Pop at={c(4)} until={c(5)} x={960} y={500}><Bubble lines={['Dealer can add to it,','and keep part of it']} w={620}/></Pop>
  <Pop at={c(5)} x={330} y={545}><Tag label="Buy rate" value="5.4%" w={380} color={C.green}/></Pop>
  <Pop at={c(6)} x={1590} y={545}><Tag label="Contract rate" value="7.4%" w={380} color={C.red}/></Pop>
  <Pop at={c(7)} x={960} y={540}><Card w={620} h={180} fill={C.red}/><T y={-25} size={38} fill="#fff">Cost of those 2 points</T><T y={55} size={76} w={900} fill="#fff">about $1,660</T></Pop>
</>; };

export const Term = ({c}) => { const t = useT(); const six = t>=c(4); return <>
  <Office/>
  <Head text="THE TERM" at={0.1}/>
  <Person x={330} y={820} mood={t>=c(9)?'happy':'neutral'}/>
  <Person kind="dale" x={1600} y={820} mood={t>=c(8)?'happy':'neutral'}/>
  <Pop at={c(1)} until={c(2)} x={960} y={420}><Tag label="Amount borrowed (car was $19,000)" value="$24,322" w={820} h={250} color={C.red}/></Pop>
  <Pop at={c(2)} x={960} y={340}><Tag label="Term" value={six?'72 months':'60 months'} w={560}/></Pop>
  <Pop at={c(2)+1} x={960} y={580}><Tag label="Monthly payment" value={t>=c(6)?'$419':'$486'} w={560} color={t>=c(6)?C.green:C.red}/></Pop>
  <Pop at={c(3)} until={c(4)} x={1400} y={470} r={10}><Card w={380} h={120} fill={C.red}/><T y={20} size={56} fill="#fff">TOO HIGH</T></Pop>
  <Pop at={c(7)} x={960} y={790}><Card w={560} h={100} fill={C.green}/><T y={17} size={48} fill="#fff">Just under $420</T></Pop>
  <Pop at={c(10)} x={960} y={950} r={-5}><Card w={460} h={120} fill={C.ink}/><T y={22} size={62} w={900} fill={C.yellow}>SIGNED</T></Pop>
</>; };

export const Yoyo = ({c}) => { const t = useT(); const yy = 520 + Math.sin(t*3)*190; return <>
  <Flat fill="#e7d6ff"/>
  <Head text={t<c(6)?'ONE MORE TRAP':'YO-YO FINANCING'} at={0.1} color="#6b3fc0"/>
  {t < c(7) ? <>
    <Person x={520} y={850} mood={t<c(2)?'happy':t<c(5)?'shock':'sad'}/>
    {t < c(2) ? <Car x={ramp(t,c(1),c(2),900,1500)} y={820}/> : <>
      <line x1={1450} y1={200} x2={1450} y2={yy} stroke={C.ink} strokeWidth={8}/>
      <circle cx={1450} cy={yy+80} r={90} fill="#6b3fc0" stroke={C.ink} strokeWidth={10}/><circle cx={1450} cy={yy+80} r={28} fill={C.yellow}/>
    </>}
    <Pop at={c(2)} until={c(3)} x={960} y={350}><Tag label="A few days later" value="RING RING" w={520}/></Pop>
    <Pop at={c(3)} until={c(5)} x={880} y={340}><Bubble lines={t<c(4)?['"Bad news."']:['"The loan fell through."']} w={660}/></Pop>
    <Pop at={c(5)} until={c(6)} x={900} y={350}><Bubble lines={['"Bring it back, or sign','a higher rate."']} w={700}/></Pop>
  </> : <>
    <Person x={340} y={850} talk={t>=c(8) && t<c(9)}/>
    <Pop at={c(7)} until={c(8)} x={1050} y={420}><Tag label="Before you drive away" value="Ask one question" w={820} h={250}/></Pop>
    <Pop at={c(8)} until={c(9)} x={1050} y={420}><Bubble lines={['"Is this financing final?"']} w={820}/></Pop>
    <Pop at={c(9)} x={1180} y={560}><Card w={760} h={640}/>
      {[0,1,2,3].map(i => <rect key={i} x={-300} y={-260+i*55} width={i===3?360:600} height={18} rx={9} fill="#c9ced9"/>)}
      <rect x={-330} y={-20} width={660} height={150} rx={16} fill="#fff1a8"/>
      <T y={40} size={38}>"Sale is subject to</T><T y={95} size={38}>lender approval"</T>
      {t>=c(10) && <><T y={210} size={44} fill={C.red}>Consider waiting for approval</T><T y={265} size={44} fill={C.red}>before you take the car.</T></>}
    </Pop>
  </>}
</>; };

export const Math_ = ({c}) => { const t = useT(); const rows=[['Car','$19,000'],['Sales tax','$1,330'],['Document fee','$599'],['Add-ons','$4,393'],['Interest','$5,871']]; return <>
  <Flat fill="#26324f"/>
  <Head text="THE REAL BILL" at={0.1} color={C.red}/>
  {rows.map((r,i) => <Pop key={i} at={c(i+1)} until={c(7)} x={700} y={270+i*122}><Row label={r[0]} value={r[1]}/></Pop>)}
  <Pop at={c(6)} until={c(7)} x={700} y={930}><Card w={900} h={140} fill={C.red}/><T x={-405} y={20} size={60} anchor="start" fill="#fff">TOTAL</T><T x={405} y={24} size={76} w={900} anchor="end" fill="#fff">$31,193</T></Pop>
  <Person x={1550} y={860} mood={t<c(6)?'neutral':'shock'}/>
  <Pop at={c(7)} x={700} y={560}><Card w={1000} h={520}/><T y={-160} size={52}>Month 1 payment: $419</T>
    <rect x={-420} y={-90} width={840} height={130} fill={C.green} stroke={C.ink} strokeWidth={8}/><rect x={-420} y={-90} width={300} height={130} fill={C.red} stroke={C.ink} strokeWidth={8}/>
    <T x={-270} y={-8} size={52} fill="#fff">$150</T><T x={150} y={-8} size={52} fill="#fff">$269</T>
    <T x={-270} y={100} size={42} fill={C.red}>interest</T><T x={150} y={100} size={42} fill={C.green}>pays down the car</T></Pop>
</>; };

export const Underwater = ({c}) => { const t = useT(); const water = ramp(t,c(4),c(4)+3,1080,640) - (t>=c(8)?ramp(t,c(8),c(9)+2,0,260):0); return <>
  <Flat fill="#d8f0ff"/>
  <Head text="TWO YEARS LATER" at={0.1} color={C.blue}/>
  <Car x={1420} y={820}/>
  <Person x={420} y={850} mood={t<c(2)?'happy':'shock'}/>
  <Pop at={c(1)} until={c(2)} x={960} y={350}><Tag label="24 payments made" value="over $10,000" w={640}/></Pop>
  <Pop at={c(2)} until={c(9)} x={660} y={340}><Tag label="Still owes" value="$17,377" color={C.red} w={480}/></Pop>
  <Pop at={c(3)} until={c(9)} x={1260} y={340}><Tag label="Car worth (assumed)" value="$13,500" w={520}/></Pop>
  <path d={`M0 ${water} ${Array.from({length:17},(_,i)=>`Q${i*120+60} ${water+Math.sin(t*3+i)*30} ${(i+1)*120} ${water}`).join(' ')} L1920 1080 L0 1080Z`} fill="#2f7fd8" opacity={0.62}/>
  <Pop at={c(4)+1} until={c(9)} x={960} y={560}><Card w={760} h={130} fill={C.red}/><T y={24} size={66} w={900} fill="#fff">$3,877 underwater</T></Pop>
  <Pop at={c(7)} until={c(9)} x={960} y={720}><Row label="Rolled into the next loan" value="+$3,877" color={C.red}/></Pop>
  <Pop at={c(9)} x={960} y={400}><Card w={1100} h={240} fill={C.ink}/><T y={-15} size={62} fill="#fff">One bad Saturday</T><T y={75} size={62} w={900} fill={C.yellow}>can become ten years.</T></Pop>
</>; };

export const Better = ({c}) => { const t = useT(); const steps=[['Get preapproved first',c(2)],['Negotiate out-the-door price',c(4)],['Say no to add-ons',c(6)],['Pick a 48-month loan',c(8)]]; return <>
  <Flat fill="#c9efd9"/>
  <Head text={t<c(2)?'REWIND':'THE BETTER SATURDAY'} at={0.1} color={C.green}/>
  <Person x={t<c(10)?1580:280} y={860} mood="happy" s={t<c(10)?1:0.85}/>
  {t < c(2) && <Pop at={c(1)} x={860} y={520}><Tag label="Same car, same Saturday" value="4 changes" w={760} h={260}/></Pop>}
  {t < c(10) && steps.map(([l,at],i) => <Pop key={i} at={at} x={760} y={300+i*160}><Card w={1100} h={120}/><g transform="translate(-475 0)"><Mark ok/></g><T x={-390} y={17} size={50} anchor="start">{i+1}. {l}</T></Pop>)}
  <Pop at={c(10)} until={c(12)} x={1100} y={420}><Tag label="Monthly payment" value="$463" w={560}/></Pop>
  <Pop at={c(11)} until={c(12)} x={1100} y={650}><Card w={560} h={110} fill={C.yellow}/><T y={17} size={48}>only $43 more</T></Pop>
  <Pop at={c(12)} x={740} y={420}><Tag label="Trap deal" value="$31,193" color={C.red} w={500} h={240}/></Pop>
  <Pop at={c(12)+0.3} x={1360} y={420}><Tag label="Better deal" value="$23,203" color={C.green} w={500} h={240}/></Pop>
  <Pop at={c(13)} x={1050} y={720}><Card w={1000} h={220} fill={C.green}/><T y={-10} size={80} w={900} fill="#fff">SAVED $7,990</T><T y={70} size={44} fill="#fff">and debt free 2 years sooner</T></Pop>
</>; };

export const Words = ({c}) => { const t = useT(); const who=(a,b)=>t>=c(a)&&t<c(b);
  const lines=[[1,2,'d',['"What monthly payment','are you looking for?"']],[2,3,'m',["\"I'm not shopping","by payment.\""]],[3,4,'m',["\"What's your out-the-door","price, in writing?\""]],[4,5,'d',['"I can help more if I','know your budget."']],[5,6,'m',['"I have my financing."']],[6,7,'m',['"I just need the price."']],[7,8,'m',['"No thank you,','to all of it."']],[8,9,'m',['"No thank you."']],[9,10,'m',['"Show me where it says','that\'s required."']],[11,12,'m',["\"I'm going to","think about it.\""]]];
  const dale = who(1,2)||who(4,5);
  return <>
  <Office/>
  <Head text="WHAT TO SAY" at={0.1} color={C.green}/>
  <Person x={460} y={830} mood="happy" talk={lines.some(([a,b,w])=>w==='m'&&who(a,b))}/>
  <Person kind={t>=c(7)&&t<c(11)?'fin':'dale'} x={1460} y={830} talk={dale} mood={t>=c(11)?'sad':'neutral'}/>
  {lines.map(([a,b,w,l]) => <Pop key={a} at={c(a)} until={c(b)} x={w==='m'?660:1260} y={300}><Bubble lines={l} w={760} tail={w==='m'?'left':'right'} fill={w==='m'?'#e2ffe9':'#fff'}/></Pop>)}
  <Pop at={c(12)} x={960} y={330}><Card w={1180} h={230} fill={C.ink}/><T y={-15} size={52} fill="#fff">A good price usually survives the night.</T><T y={70} size={60} w={900} fill={C.yellow}>Pressure usually won't.</T></Pop>
</>; };

export const Already = ({c}) => <>
  <Flat fill="#ffe2cc"/>
  <Head text="ALREADY SIGNED?" at={0.1} color="#d9621e"/>
  <Person x={1600} y={860} mood="neutral"/>
  <Pop at={c(2)} x={730} y={340}><Card w={1140} h={190}/><g transform="translate(-485 0)"><Mark/></g><T x={-400} y={-12} size={48} anchor="start">Don't count on a cooling-off period.</T><T x={-400} y={50} size={38} anchor="start" fill={C.grey}>In most car purchases, signed is final.</T></Pop>
  {[[4,'Cancel add-ons','Often a partial refund. Ask in writing.'],[5,'Get a refinance quote','Try a credit union.'],[6,'Pay extra on principal','Check for a prepayment penalty first.']].map(([i,a,b],n) => <Pop key={i} at={c(i)} x={730} y={560+n*180}><Card w={1140} h={150}/><g transform="translate(-485 0)"><Mark ok/></g><T x={-400} y={-5} size={48} anchor="start">{a}</T><T x={-400} y={48} size={36} anchor="start" fill={C.grey}>{b}</T></Pop>)}
</>;

export const Outro = ({c}) => { const t = useT(); return <>
  <Flat fill="#2e3a59"/>
  <Person x={420} y={850} mood={t<c(4)?'happy':'shock'}/>
  <Pop at={0.2} until={c(2)} x={1150} y={420}><Card w={900} h={300}/><T y={-30} size={52}>One question cost him</T><T y={90} size={100} w={900} fill={C.red}>$12,193</T></Pop>
  <Pop at={c(3)} until={c(4)} x={900} y={330}><Bubble lines={['"Let\'s talk about','the price."']} w={640}/></Pop>
  {t>=c(4) && <Person kind="dale" x={1620} y={850} mood="smug"/>}
  <Pop at={c(4)} x={1020} y={330}><Card w={900} h={280} fill={C.yellow}/><T y={-60} size={44}>NEXT VIDEO</T><T y={20} size={62} w={900}>Marcus co-signs a loan</T><T y={95} size={44}>for a friend</T></Pop>
  <Pop at={c(6)} x={1020} y={640}><Card w={520} h={140} fill={C.red}/><T y={24} size={70} w={900} fill="#fff">SUBSCRIBE</T></Pop>
</>; };
