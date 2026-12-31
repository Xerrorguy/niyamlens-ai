export const SAMPLES = {
  "Secret Santa — sample rules": [
    "Teams must have 1 to 3 members. Solo participation is allowed. Participants must create a new GitHub repository.",
    "Past projects are prohibited. Participants must provide a repository link and a live demo link. Submissions close on 1 January at 11:59 PM."
  ],
  "Conflicting competition policy — fictional": [
    "Team size must be at least 4 members. Applications must have at most 5 pages.",
    "Team size must be at most 3 members. Applications must have at least 7 pages."
  ],
  "Conditional rules — fictional": [
    "Teams must have at most 3 members. Teams may have at least 4 members if an organizer grants an exception.",
    "Attendance must be at least 75 percent. A project summary is required."
  ]
};
export const SUBJECTS=["team size","page count","word count","attendance percentage","repository","project"];
const conditional=/\b(if|unless|except|exception|provided that|only when|for students|for applicants|for teams|may be waived|either|or|some|certain)\b/i;
const cue=/\b(must|shall|required|mandatory|prohibited|not allowed|permitted|allowed|deadline|submissions? (?:open|close)|hackathon ends|at least|at most|minimum|maximum|no fewer|no more)\b/i;
const normalize=s=>String(s??"").replace(/\s+/g," ").trim();
export function parseConstraint(s) {
  const t=s.toLowerCase();
  if(conditional.test(t)) return null;
  if(/\b(?:new github repositor(?:y|ies) (?:is|are) required|must create a new github repository|must use a new (?:github )?repository|old (?:github )?repositories are (?:prohibited|not allowed))\b/.test(t)) return {subject:"repository",allowed:"new"};
  if(/\b(?:past projects|previously developed projects|old projects) (?:are|is) (?:prohibited|not allowed)\b|\b(?:must develop a new project|must be developed during the hackathon)\b/.test(t)) return {subject:"project",allowed:"new"};
  const subjects=[
    ["team size",/\b(team size|teams?|members per team)\b/],
    ["page count",/\b(page count|number of pages|pages?)\b/],
    ["word count",/\b(word count|number of words|words?)\b/],
    ["attendance percentage",/\b(attendance|attendance percentage)\b/]
  ].filter(([,p])=>p.test(t));
  if(subjects.length!==1 || /\b(not at least|not at most|not exactly)\b/.test(t)) return null;
  const subject=subjects[0][0];
  if(subject==="attendance percentage"&&!/%|percent/.test(t)) return null;
  let min=null,max=null;
  const range=t.match(/\b(?:between\s+)?(\d+)\s*(?:to|and|[-–])\s*(\d+)\b/);
  if(range&&(/between/.test(t)||/\b(must|shall|required)\b/.test(t))){min=Number(range[1]);max=Number(range[2]);}
  const lo=t.match(/\b(?:at least|minimum(?: of)?|no fewer than)\s+(\d+)/);
  const hi=t.match(/\b(?:at most|maximum(?: of)?|no more than)\s+(\d+)/);
  const eq=t.match(/\bexactly\s+(\d+)/);
  if(lo) min=Number(lo[1]);
  if(hi) max=Number(hi[1]);
  if(eq) min=max=Number(eq[1]);
  if(min===null&&max===null) return null;
  if([min,max].some(v=>v!==null&&!Number.isSafeInteger(v)))return null;
  return {subject,minimum:min,maximum:max};
}
function category(s,c){
  if(/\b(unless|except|exception)\b/i.test(s))return "Exception";
  if(/\b(prohibited|not allowed|forbidden)\b/i.test(s))return "Restriction";
  if(/\b(deadline|submissions? (?:open|close)|hackathon ends)\b/i.test(s))return "Deadline";
  if(c&&["team size","attendance percentage"].includes(c.subject)||/\b(eligible|participation is allowed)\b/i.test(s))return "Eligibility";
  return "Requirement";
}
export function analyze(pages,title){
  if(!pages.length||!pages.some(p=>normalize(p)))throw Error("Enter readable policy text.");
  if(pages.length>100||pages.join("").length>200000)throw Error("Limit: 100 pages and 200,000 characters.");
  const rules=[];
  pages.forEach((p,i)=>normalize(p).split(/(?<=[.!?;])\s+/).forEach(clause=>{
    if(!cue.test(clause))return;
    const constraint=parseConstraint(clause);
    rules.push({rule_id:"R-"+String(rules.length+1).padStart(3,"0"),title:constraint?.subject??clause.slice(0,68),category:category(clause,constraint),description:clause,source_page:i+1,evidence:clause,constraint});
  }));
  return {title,pages,rules};
}
export function detectConflicts(rules){
  const results=[];
  for(let i=0;i<rules.length;i++)for(let j=i+1;j<rules.length;j++){
    const a=rules[i],b=rules[j],x=a.constraint,y=b.constraint;
    if(!x||!y||x.subject!==y.subject)continue;
    const low=[x.minimum,y.minimum].filter(Number.isFinite);
    const high=[x.maximum,y.maximum].filter(Number.isFinite);
    if((low.length&&high.length&&Math.max(...low)>Math.min(...high))||(x.allowed&&y.allowed&&x.allowed!==y.allowed)){
      results.push({subject:x.subject,rule_ids:[a.rule_id,b.rule_id],sources:[a,b].map(r=>({page:r.source_page,quote:r.evidence})),reason:"The extracted unconditional constraints have no common allowed value."});
    }
  }
  return results;
}
export function evaluate(rules,facts){
  const assessments=rules.map(r=>{
    const c=r.constraint,v=c?facts[c.subject]:undefined;
    let status="Unknown",reasoning="Manual review required: unsupported rule.";
    let missing_information=["Review the cited source."];
    if(c){
      if(v===null||v===undefined||v===""){
        reasoning="Missing explicit "+c.subject+".";missing_information=["Provide "+c.subject+"."];
      }else if((c.allowed&&["new","old"].includes(v))||(!c.allowed&&Number.isSafeInteger(v)&&v>=0)){
        const ok=c.allowed?v===c.allowed:(c.minimum==null||v>=c.minimum)&&(c.maximum==null||v<=c.maximum);
        status=ok?"Satisfied":"Violated";
        reasoning=c.subject+": "+v+". This "+(ok?"fits":"does not fit")+" the constraint.";
        missing_information=[];
      }
    }
    return {...r,status,reasoning,missing_information};
  });
  const overall_status=assessments.some(a=>a.status==="Violated")?"Rule Conflict Detected":assessments.some(a=>a.status==="Unknown")?"More Information Required":assessments.length?"Assessed Conditions Satisfied":"No rules to evaluate";
  return {overall_status,facts,assessments};
}
