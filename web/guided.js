const modules = ["Modeling", "Optimization", "Optimal Control", "Receding Horizon Control"];
const icon = name => `<svg class="icon" aria-hidden="true"><use href="#icon-${name}"/></svg>`;

export function guidedStudy({main, esc, getState}) {
  let toastTimer;
  function quests(rewards) {
    return `<section class="quest-panel"><div class="quest-title"><h2>Today’s quests</h2><span>${rewards.quests.filter(q=>q.done).length} / 3 complete</span></div>
      <p>Complete all three for a 40 XP bonus.</p><ul class="quest-list">${rewards.quests.map(q=>`<li><a href="${q.href}">
      <span class="quest-marker ${q.done?'done':''}">${q.done?icon('check'):''}</span><span><strong>${esc(q.title)}${q.done?' · Complete':''}</strong><small>${esc(q.detail)}</small></span>${icon('arrow')}</a></li>`).join('')}</ul></section>`;
  }
  function week(rewards) {
    return `<div class="week" aria-label="Activity over the past seven days">${rewards.week.map(day=>`<span class="week-day" title="${day.day}: ${day.active?'studied':'no saved activity'}"><span>${new Date(day.day+'T12:00:00').toLocaleDateString('en-US',{weekday:'short'}).slice(0,1)}</span>
      <span class="day-mark ${day.active?'active':''}">${day.active?icon('check'):day.day.slice(-2)}</span><span class="sr-only">${day.active?'Studied':'No saved activity'} ${day.day}</span></span>`).join('')}</div>`;
  }
  function level(rewards) {
    return `<div class="level-line"><span>${rewards.xp.toLocaleString()} total XP</span><span>${rewards.next_level_xp} XP to level ${rewards.level+1}</span></div><progress class="track" value="${rewards.level_xp}" max="200" aria-label="Progress to the next experience level"></progress>`;
  }
  function overview() {
    const state = getState(), rewards = state.rewards;
    const next = state.recommendations[0] || {title:'Choose your next topic',href:'#curriculum',kind:'lesson',minutes:20,reason:'Explore the course and choose a concept to review.'};
    const nextQuestion = next.kind==='midterm' ? state.questions.find(q=>q.id===next.id) : null;
    const title = nextQuestion?.title || next.title;
    const mastered = state.questions.filter(q=>q.mastered).length;
    const reviewed = state.topics.filter(t=>t.completed).length;
    const lesson = state.topics.find(t=>!t.completed && !t.awaiting) || state.topics.find(t=>!t.awaiting);
    const queue = [next, ...(lesson && next.href!==`#lesson/${lesson.id}` ? [{title:lesson.title,href:`#lesson/${lesson.id}`,minutes:20,reason:lesson.completed?'Revisit the method.':'Build the concept.'}]:[]),
      {title:'Put the method into practice',href:'#practice',minutes:10,reason:'Try a generated problem.'}].slice(0,3);
    main.innerHTML = `<div class="page-heading"><div><h1>Your next study session</h1><p>A useful next step, followed by a little momentum.</p></div><div class="exam-label">Final exam<strong>December 16 · 3–6 PM</strong>Four pages of notes · Cumulative</div></div>
      <div class="today-columns"><section class="next-task"><div class="next-top"><span>Recommended next</span><span class="source-tag">${nextQuestion?'Original midterm':'Course lesson'}</span></div>
        <div class="next-body"><h2>${esc(title)}</h2><p>${esc(next.reason)} ${nextQuestion?'Work independently, then compare your answer with the official solution.':'Review the explanation, work the example and save your notes.'}</p>
        ${nextQuestion?.id===1?'<div class="task-equation" id="next-formula" aria-label="Forward Euler discretization">A_d = I + TₛA_c</div>':''}
        <div class="actions"><a class="button" href="${next.href}">${nextQuestion?(next.href.endsWith('/retention')?'Start due review':'Start independent practice'):'Open the lesson'} ${icon('arrow')}</a>${nextQuestion?`<a href="#q/${nextQuestion.id}/guided">Use guided practice</a>`:''}</div></div>
        <footer class="next-foot"><span>${next.minutes} minute session</span><span>${nextQuestion?`Question ${nextQuestion.id} · ${nextQuestion.points} points`:'Notes and review saved locally'}</span></footer></section>
      <aside class="queue-panel"><h2>A suggested study queue</h2><p>A small plan for your next session.</p><ol class="study-queue">${queue.map(task=>`<li><a href="${task.href}">${esc(task.title.replace(/^Question \d+ · /,''))}</a><small>${task.minutes} min · ${esc(task.reason)}</small></li>`).join('')}</ol><a href="#planner" class="button secondary">Adjust your study plan</a></aside></div>
      <section class="section"><div class="section-heading"><h2>Your course progress</h2><a href="#midterm">View midterm mastery</a></div><div class="progress-strip"><div><label for="lesson-progress">Lesson reviews<strong>${reviewed} / ${state.topics.length}</strong></label><progress id="lesson-progress" class="track" max="${state.topics.length}" value="${reviewed}"></progress></div><div><label for="mastery-progress">Independent mastery<strong>${mastered} / 10</strong></label><progress id="mastery-progress" class="track" max="10" value="${mastered}"></progress></div></div></section>
      <div class="game-section">${quests(rewards)}<section class="journey-summary"><h2>${icon('award')}Level ${rewards.level} · Keep building</h2><p>${rewards.today_xp?`${rewards.today_xp} XP earned today. Your work is adding up.`:'Every reviewed lesson and assessed attempt is a step forward.'}</p>${level(rewards)}${week(rewards)}<p>${rewards.streak?`${rewards.streak}-day study streak`:'Your next saved study activity starts a streak.'}</p><a href="#journey">See your achievements ${icon('arrow')}</a></section></div>
      <section class="section"><div class="section-heading"><h2>Continue through the course</h2><a href="#curriculum">All lessons</a></div><div class="module-list">${modules.map((name,index)=>{const topics=state.topics.filter(t=>t.module===index);return `<a class="module-row" href="#curriculum/${index}"><span class="module-glyph">${index+1}</span><span><strong>${name}</strong><small>${topics.filter(t=>t.completed).length} of ${topics.length} lessons reviewed</small></span>${icon('arrow')}</a>`;}).join('')}</div></section>`;
    if(window.katex && main.querySelector('#next-formula')) window.katex.render('A_d = I + T_s A_c',main.querySelector('#next-formula'),{throwOnError:false});
  }
  function journey() {
    const rewards = getState().rewards;
    const streakNote = rewards.week.at(-1).active ? 'You have through tomorrow to keep it going.' : 'Study today to keep it going.';
    main.innerHTML = `<h1>Your study journey</h1><p class="muted">Build a habit. Notice your progress. Keep the focus on understanding.</p>
      <div class="journey-layout"><section class="level-panel"><h2>Level ${rewards.level}</h2><p>${rewards.today_xp} XP earned today · ${rewards.active_days} active study days</p>${level(rewards)}${week(rewards)}<p>${rewards.streak?`${rewards.streak}-day study streak. ${streakNote}`:'Save a lesson review or an assessed attempt to begin your next streak.'} Your earned XP stays with you when you take a break.</p></section>${quests(rewards)}</div>
      <section class="section"><div class="section-heading"><h2>Your achievements</h2><span class="muted">${rewards.badges.filter(b=>b.earned).length} of ${rewards.badges.length} earned</span></div><div class="badge-list">${rewards.badges.map(b=>`<article class="badge ${b.earned?'earned':''}">${icon('award')}<div><h3>${esc(b.title)}</h3><p>${esc(b.description)}</p><small>${b.earned?'Earned':'In progress'}</small></div></article>`).join('')}</div></section>
      <details><summary>How you earn XP</summary><div class="source"><p>First lesson review: 25 XP. An assessed original-question attempt: 15 XP, plus 15 for a correct answer. Guided attempts: 10 XP, plus 10 for correct. Retention attempts add 10 XP. Generated practice: 10 XP, plus 10 for correct.</p><p>Each question or generated method earns its best award once per day. Repeated saves and ungraded drafts earn no XP. Completing all three daily quests adds 40 XP. A new level takes 200 XP.</p><p>Experience levels reflect participation. Independent mastery still requires correct work on two different days, checked against the official solution. Earlier saved work counts toward XP; earlier lesson reviews without dates do not create a study streak.</p></div></details><div class="actions"><a class="button" href="#home">Choose your next task ${icon('arrow')}</a></div>`;
  }
  function updateShell(previous) {
    const rewards = getState().rewards;
    document.querySelector('#xp-chip').textContent=`Level ${rewards.level} · ${rewards.xp.toLocaleString()} XP`;
    document.querySelector('#rail-level').textContent=`Level ${rewards.level} · ${rewards.badges.filter(b=>b.earned).length} achievements`;
    if(!previous || rewards.xp<=previous.xp) return;
    const badges=rewards.badges.filter(b=>b.earned && !previous.badges.find(old=>old.id===b.id)?.earned);
    const toast=document.querySelector('#reward-toast');
    toast.innerHTML=`<strong>+${rewards.xp-previous.xp} XP · Progress saved</strong><small>${rewards.level>previous.level?`You reached level ${rewards.level}. `:''}${badges.length?`Achievement earned: ${badges.map(b=>esc(b.title)).join(', ')}.`:`${rewards.next_level_xp} XP to your next level.`}</small>`;
    toast.classList.add('visible');
    clearTimeout(toastTimer);toastTimer=setTimeout(()=>toast.classList.remove('visible'),6500);
  }
  return {overview, journey, updateShell};
}
