#!/usr/bin/env python3
"""
GameHub 批量游戏生成器
生成 1000 款可玩的小游戏，全部移动端触控适配。
每种玩法引擎 × 多种配置变体 = 大量游戏。
"""
import os, json, random, math

GAME_DIR = r"D:\bai00829\gamehub\static\games"
os.makedirs(GAME_DIR, exist_ok=True)

random.seed(2026)

# ============ 基础 HTML 壳（所有游戏共用，移动端优化） ============
def shell(title, color, emoji, desc, control_html, game_js, hint):
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover, maximum-scale=1.0, user-scalable=no">
<meta name="apple-mobile-web-app-capable" content="yes">
<title>{title} · GameHub</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box;-webkit-tap-highlight-color:transparent}}
body{{background:#0f1222;color:#eef0ff;font-family:-apple-system,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif;display:flex;flex-direction:column;align-items:center;min-height:100vh;padding:calc(env(safe-area-inset-top) + 14px) 12px calc(env(safe-area-inset-bottom) + 14px);user-select:none;-webkit-user-select:none}}
h1{{font-size:18px;margin:6px 0 4px;text-align:center}}
h1 span{{color:{color}}}
#scorebar{{display:flex;gap:20px;margin:10px 0 12px;font-size:13px;color:#9aa0d8}}
#scorebar b{{color:{color};font-size:17px}}
#game{{position:relative;width:min(420px,100%);aspect-ratio:1;background:#171a35;border:2px solid #2e3470;border-radius:14px;overflow:hidden;touch-action:none}}
canvas{{display:block;width:100%;height:100%}}
#msg{{position:absolute;inset:0;background:rgba(15,18,34,.92);display:none;flex-direction:column;align-items:center;justify-content:center;gap:14px;z-index:5}}
#msg.show{{display:flex}}
#msg h2{{font-size:24px;color:{color}}}
button{{padding:12px 34px;border:none;border-radius:26px;background:linear-gradient(135deg,#6c5ce7,#a29bfe);color:#fff;font-size:15px;font-weight:700;cursor:pointer;touch-action:manipulation}}
button:active{{transform:scale(.95)}}
{control_html}
.hint{{color:#9aa0d8;font-size:11px;margin-top:10px;text-align:center;line-height:1.6}}
</style>
</head>
<body>
<h1>{emoji} <span>{title}</span></h1>
<div id="scorebar"><div>得分 <b id="score">0</b></div><div id="extra">最高 <b id="best">0</b></div></div>
<div id="game">
  <canvas id="cv"></canvas>
  <div id="msg"><h2 id="msgTitle">开始</h2><button id="startBtn">▶ 开始</button></div>
</div>
<div class="hint">{hint}</div>
<script>
{game_js}
</script>
</body>
</html>"""

# ============ 玩法引擎 1: 反应点击（点目标） ============
def gen_reaction(idx, config):
    name = config['name']
    color = config['color']
    emoji = config['emoji']
    speed = config['speed']        # 目标持续时间 ms
    size = config['size']          # 目标大小比例
    target_count = config['targets']
    desc = config['desc']
    score_need = config['need']
    
    js = f"""
const cv=document.getElementById('cv'),ctx=cv.getContext('2d');
let score=0,best=+localStorage.getItem('game{idx}')||0,running=false,targets=[],timer=null;
document.getElementById('best').textContent=best;
function resize(){{const r=cv.getBoundingClientRect();cv.width=r.width*2;cv.height=r.height*2;}}
window.addEventListener('resize',resize);resize();
function spawn(){{
  targets=[];
  for(let i=0;i<{target_count};i++){{
    targets.push({{x:Math.random()*0.85+0.07,y:Math.random()*0.85+0.07,t:Date.now()+{speed},r:{size}}});
  }}
}}
function draw(){{
  ctx.clearRect(0,0,cv.width,cv.height);
  targets.forEach(t=>{{
    const remain=t.t-Date.now();
    const alpha=Math.max(0.15,remain/{speed});
    ctx.globalAlpha=alpha;
    ctx.fillStyle='{color}';
    ctx.beginPath();ctx.arc(t.x*cv.width,t.y*cv.height,t.r*cv.width,0,Math.PI*2);ctx.fill();
    ctx.globalAlpha=1;
    ctx.strokeStyle='rgba(255,255,255,.5)';ctx.lineWidth=2;
    ctx.beginPath();ctx.arc(t.x*cv.width,t.y*cv.height,t.r*cv.width,0,Math.PI*2);ctx.stroke();
  }});
  ctx.fillStyle='#9aa0d8';ctx.font='bold 14px sans-serif';ctx.textAlign='center';
  ctx.fillText('点击所有目标!',cv.width/2,cv.height-30);
}}
cv.addEventListener('touchstart',e=>{{e.preventDefault();const r=cv.getBoundingClientRect();const x=(e.touches[0].clientX-r.left)/r.width,y=(e.touches[0].clientY-r.top)/r.height;hit(x,y);}},{{passive:false}});
cv.addEventListener('click',e=>{{const r=cv.getBoundingClientRect();const x=(e.clientX-r.left)/r.width,y=(e.clientY-r.top)/r.height;hit(x,y);}});
function hit(x,y){{
  if(!running)return;
  for(let i=targets.length-1;i>=0;i--){{
    const t=targets[i];
    const dx=(x-t.x),dy=(y-t.y),dist=Math.sqrt(dx*dx+dy*dy);
    if(dist<t.r){{
      targets.splice(i,1);
      score+=1;document.getElementById('score').textContent=score;
      if(score>best){{best=score;localStorage.setItem('game{idx}',best);document.getElementById('best').textContent=best;}}
      break;
    }}
  }}
  if(targets.length===0){{win();return;}}
}}
function tick(){{
  if(!running)return;
  const now=Date.now();
  targets=targets.filter(t=>t.t>now);
  if(targets.length===0&&running){{gameOver();return;}}
  draw();
  requestAnimationFrame(tick);
}}
function start(){{
  score=0;running=true;
  document.getElementById('score').textContent='0';
  document.getElementById('msg').classList.remove('show');
  spawn();draw();
  setTimeout(()=>{{if(running)requestAnimationFrame(tick);}},50);
  timer=setTimeout(gameOver,{speed}+1200);
}}
function win(){{
  running=false;clearTimeout(timer);
  document.getElementById('msgTitle').textContent='🎉 通关!';
  document.getElementById('msg').classList.add('show');
}}
function gameOver(){{
  running=false;
  document.getElementById('msgTitle').textContent='⏰ 时间到';
  document.getElementById('msg').classList.add('show');
}}
document.getElementById('startBtn').addEventListener('click',start);
draw();
"""
    return shell(name, color, emoji, desc, '', js, '点击出现的所有目标 · 触屏/鼠标均可')

# ============ 玩法引擎 2: 数字速算 ============
def gen_math(idx, config):
    name = config['name']
    color = config['color']
    emoji = config['emoji']
    op = config['op']           # '+', '-', '*'
    max_num = config['max_num']
    time_limit = config['time']
    desc = config['desc']
    
    js = f"""
const cv=document.getElementById('cv'),ctx=cv.getContext('2d');
let score=0,best=+localStorage.getItem('game{idx}')||0,running=false,timeLeft={time_limit},a=0,b=0,answer=0,choices=[],timer=null,countTimer=null;
document.getElementById('best').textContent=best;
function resize(){{const r=cv.getBoundingClientRect();cv.width=r.width*2;cv.height=r.height*2;}}
window.addEventListener('resize',resize);resize();
function newQ(){{
  a=Math.floor(Math.random()*{max_num})+1;
  b=Math.floor(Math.random()*{max_num})+1;
  if('{op}'==='*'){{a=Math.floor(Math.random()*9)+2;b=Math.floor(Math.random()*9)+2;}}
  answer=eval(a+'{op}'+b);
  const wrongs=new Set();
  while(wrongs.size<3){{
    const w=answer+Math.floor(Math.random()*7)-3;
    if(w!==answer&&w>=0)wrongs.add(w);
  }}
  choices=[answer,...wrongs].sort(()=>Math.random()-0.5);
}}
function draw(){{
  ctx.clearRect(0,0,cv.width,cv.height);
  ctx.fillStyle='#eef0ff';ctx.font='bold 52px sans-serif';ctx.textAlign='center';
  ctx.fillText(a+' {op} '+b+' = ?',cv.width/2,cv.height*0.32);
  const bw=cv.width*0.22,bh=cv.height*0.16;
  choices.forEach((c,i)=>{{
    const col=i%2,row=Math.floor(i/2);
    const x=cv.width*0.14+col*bw*1.25,y=cv.height*0.5+row*bh*1.35;
    ctx.fillStyle='#2e3470';
    ctx.beginPath();ctx.roundRect(x,y,bw,bh,12);ctx.fill();
    ctx.fillStyle='#eef0ff';ctx.font='bold 34px sans-serif';
    ctx.fillText(c,x+bw/2,y+bh/2+12);
  }});
  ctx.fillStyle='#9aa0d8';ctx.font='bold 20px sans-serif';
  ctx.fillText('⏱ '+timeLeft+'s   得分 '+score,cv.width/2,cv.height*0.14);
}}
cv.addEventListener('touchstart',e=>{{e.preventDefault();tap(e.touches[0]);}},{{passive:false}});
cv.addEventListener('click',e=>{{const r=cv.getBoundingClientRect();tap({{clientX:e.clientX,clientY:e.clientY}});}});
function tap(t){{
  if(!running)return;
  const r=cv.getBoundingClientRect();
  const x=(t.clientX-r.left)/r.width,y=(t.clientY-r.top)/r.height;
  const bw=0.22,bh=0.16;
  choices.forEach((c,i)=>{{
    const col=i%2,row=Math.floor(i/2);
    const cx=0.14+col*bw*1.25,cy=0.5+row*bh*1.35;
    if(x>cx&&x<cx+bw&&y>cy&&y<cy+bh){{
      if(c===answer){{
        score+=10;document.getElementById('score').textContent=score;
        if(score>best){{best=score;localStorage.setItem('game{idx}',best);document.getElementById('best').textContent=best;}}
        newQ();
      }}else{{
        gameOver();
      }}
      draw();return;
    }}
  }});
}}
function tick(){{
  timeLeft--;
  if(timeLeft<=0){{gameOver();return;}}
  draw();
}}
function start(){{
  score=0;timeLeft={time_limit};running=true;
  document.getElementById('score').textContent='0';
  document.getElementById('msg').classList.remove('show');
  newQ();draw();
  clearInterval(countTimer);countTimer=setInterval(tick,1000);
}}
function gameOver(){{
  running=false;clearInterval(countTimer);
  document.getElementById('msgTitle').textContent='💥 结束! 得分 '+score;
  document.getElementById('msg').classList.add('show');
}}
document.getElementById('startBtn').addEventListener('click',start);
newQ();draw();
"""
    return shell(name, color, emoji, desc, '', js, f'选择正确答案 · {time_limit}秒限时 · 触屏/鼠标点击')

# ============ 玩法引擎 3: 接物（掉落接住） ============
def gen_catch(idx, config):
    name = config['name']
    color = config['color']
    emoji = config['emoji']
    speed = config['speed']
    items = config['items']
    bad_rate = config['bad_rate']
    desc = config['desc']
    
    js = f"""
const cv=document.getElementById('cv'),ctx=cv.getContext('2d');
let score=0,best=+localStorage.getItem('game{idx}')||0,running=false,lives=3;
let basket={{x:0.5,w:0.18}},drops=[],loop=null,spawnTimer=null;
document.getElementById('best').textContent=best;
function resize(){{const r=cv.getBoundingClientRect();cv.width=r.width*2;cv.height=r.height*2;}}
window.addEventListener('resize',resize);resize();
const GOOD=['🍎','🍊','🍋','🍇','🍓','🍑','🥝','🍒','⭐','💎','🪙','🎁'];
const BAD=['💣','☠️','🦂','🐍','🔥'];
function spawn(){{
  const isBad=Math.random()<{bad_rate};
  drops.push({{
    x:Math.random()*0.9+0.05,
    y:-0.05,
    vy:{speed}+Math.random()*0.3,
    emoji:isBad?BAD[Math.floor(Math.random()*BAD.length)]:GOOD[Math.floor(Math.random()*GOOD.length)],
    bad:isBad
  }});
}}
function draw(){{
  ctx.clearRect(0,0,cv.width,cv.height);
  // 篮子
  ctx.fillStyle='{color}';
  ctx.beginPath();
  const bw=basket.w*cv.width;
  ctx.roundRect((basket.x-basket.w/2)*cv.width,cv.height-bw*0.5,bw,bw*0.5,10);ctx.fill();
  // 掉落物
  drops.forEach(d=>{{
    ctx.font='26px sans-serif';ctx.textAlign='center';
    ctx.fillText(d.emoji,d.x*cv.width,d.y*cv.height);
  }});
  ctx.fillStyle='#9aa0d8';ctx.font='bold 16px sans-serif';ctx.textAlign='center';
  ctx.fillText('接住好东西，避开炸弹!',cv.width/2,cv.height-20);
}}
cv.addEventListener('touchmove',e=>{{e.preventDefault();const r=cv.getBoundingClientRect();basket.x=(e.touches[0].clientX-r.left)/r.width;}},{{passive:false}});
cv.addEventListener('touchstart',e=>{{e.preventDefault();const r=cv.getBoundingClientRect();basket.x=(e.touches[0].clientX-r.left)/r.width;}},{{passive:false}});
cv.addEventListener('mousemove',e=>{{const r=cv.getBoundingClientRect();basket.x=(e.clientX-r.left)/r.width;}});
function tick(){{
  if(!running)return;
  drops.forEach(d=>{{d.y+=d.vy/60;}});
  drops=drops.filter(d=>{{
    if(d.y>0.92){{
      // 接住判定
      if(Math.abs(d.x-basket.x)<basket.w/2+0.03){{
        if(d.bad){{lives--;if(lives<=0)gameOver();}}
        else{{score++;document.getElementById('score').textContent=score;if(score>best){{best=score;localStorage.setItem('game{idx}',best);document.getElementById('best').textContent=best;}}}}
        return false;
      }}
      return false;
    }}
    return true;
  }});
  draw();
  loop=requestAnimationFrame(tick);
}}
function start(){{
  score=0;lives=3;running=true;drops=[];
  document.getElementById('score').textContent='0';
  document.getElementById('msg').classList.remove('show');
  clearInterval(spawnTimer);spawnTimer=setInterval(spawn,{500 if speed*100 > 400 else 900 - speed*100});
  cancelAnimationFrame(loop);loop=requestAnimationFrame(tick);
}}
function gameOver(){{
  running=false;clearInterval(spawnTimer);cancelAnimationFrame(loop);
  document.getElementById('msgTitle').textContent='💥 结束! 得分 '+score;
  document.getElementById('msg').classList.add('show');
}}
document.getElementById('startBtn').addEventListener('click',start);
draw();
"""
    return shell(name, color, emoji, desc, '', js, '左右滑动/移动接住好东西 · 避开炸弹 · 3条命')

# ============ 玩法引擎 4: 记忆序列（Simon 玩法） ============
def gen_simon(idx, config):
    name = config['name']
    color = config['color']
    emoji = config['emoji']
    max_round = config['rounds']
    speed = config['speed']
    desc = config['desc']
    
    js = f"""
const cv=document.getElementById('cv'),ctx=cv.getContext('2d');
let score=0,best=+localStorage.getItem('game{idx}')||0,running=false;
let seq=[],playerIdx=0,showing=false,round=0,timeout=null;
document.getElementById('best').textContent=best;
const COLORS=['#ff7675','#55efc4','#74b9ff','#fdcb6e'];
function resize(){{const r=cv.getBoundingClientRect();cv.width=r.width*2;cv.height=r.height*2;}}
window.addEventListener('resize',resize);resize();
function draw(highlight=-1){{
  ctx.clearRect(0,0,cv.width,cv.height);
  const gap=8;
  COLORS.forEach((c,i)=>{{
    const col=i%2,row=Math.floor(i/2);
    const x=col*(cv.width/2),y=row*(cv.height/2);
    ctx.fillStyle=i===highlight?c:c+'88';
    ctx.beginPath();
    ctx.roundRect(x+gap,y+gap,cv.width/2-gap*2,cv.height/2-gap*2,16);ctx.fill();
  }});
  if(!showing){{
    ctx.fillStyle='#eef0ff';ctx.font='bold 26px sans-serif';ctx.textAlign='center';
    ctx.fillText('第 '+round+' 轮',cv.width/2,cv.height/2+9);
  }}
}}
function showSeq(){{
  showing=true;playerIdx=0;
  let i=0;
  function step(){{
    if(!running)return;
    if(i>=seq.length){{showing=false;draw();return;}}
    draw(seq[i]);
    setTimeout(()=>{{draw();i++;step();}},{speed});
  }}
  step();
}}
cv.addEventListener('touchstart',e=>{{e.preventDefault();tap(e.touches[0]);}},{{passive:false}});
cv.addEventListener('click',e=>{{const r=cv.getBoundingClientRect();tap({{clientX:e.clientX,clientY:e.clientY}});}});
function tap(t){{
  if(!running||showing)return;
  const r=cv.getBoundingClientRect();
  const x=(t.clientX-r.left)/r.width,y=(t.clientY-r.top)/r.height;
  const col=x<0.5?0:1,row=y<0.5?0:1;
  const i=row*2+col;
  if(i===seq[playerIdx]){{
    playerIdx++;
    draw(i);
    setTimeout(()=>draw(),150);
    if(playerIdx>=seq.length){{
      round++;
      score=round*10;
      document.getElementById('score').textContent=score;
      if(score>best){{best=score;localStorage.setItem('game{idx}',best);document.getElementById('best').textContent=best;}}
      if(round>={max_round}){{win();return;}}
      setTimeout(()=>{{
        seq.push(Math.floor(Math.random()*4));
        showSeq();
      }},600);
    }}
  }}else{{
    gameOver();
  }}
}}
function start(){{
  score=0;round=1;seq=[Math.floor(Math.random()*4)];running=true;
  document.getElementById('score').textContent='0';
  document.getElementById('msg').classList.remove('show');
  setTimeout(showSeq,400);
}}
function win(){{
  running=false;
  document.getElementById('msgTitle').textContent='🎉 通关!';
  document.getElementById('msg').classList.add('show');
}}
function gameOver(){{
  running=false;
  document.getElementById('msgTitle').textContent='💥 记错了! 得分 '+score;
  document.getElementById('msg').classList.add('show');
}}
document.getElementById('startBtn').addEventListener('click',start);
draw();
"""
    return shell(name, color, emoji, desc, '', js, '记住颜色闪亮的顺序并依次点击 · 共'+str(max_round)+'轮')

# ============ 玩法引擎 5: 方块消除（10x10 简化） ============
def gen_block(idx, config):
    name = config['name']
    color = config['color']
    emoji = config['emoji']
    grid_size = config['grid']
    desc = config['desc']
    
    js = f"""
const cv=document.getElementById('cv'),ctx=cv.getContext('2d');
let score=0,best=+localStorage.getItem('game{idx}')||0,running=false;
const N={grid_size};
let board=Array.from({{length:N}},()=>Array(N).fill(0));
let curShape=[],curX=0,curY=0;
document.getElementById('best').textContent=best;
const SHAPES=[[[1,1,1]],[[1],[1],[1]],[[1,1],[1,1]],[[1,0],[1,1]],[[0,1],[1,1]],[[1,1,1],[0,1,0]]];
function resize(){{const r=cv.getBoundingClientRect();cv.width=r.width*2;cv.height=r.height*2;}}
window.addEventListener('resize',resize);resize();
function newShape(){{
  curShape=SHAPES[Math.floor(Math.random()*SHAPES.length)];
  curX=Math.floor((N-curShape[0].length)/2);
  curY=0;
  if(!canPlace(curX,curY,curShape))gameOver();
}}
function canPlace(x,y,s){{
  for(let r=0;r<s.length;r++)for(let c=0;c<s[r].length;c++){{
    if(!s[r][c])continue;
    const nx=x+c,ny=y+r;
    if(nx<0||nx>=N||ny>=N)return false;
    if(board[ny][nx])return false;
  }}
  return true;
}}
function place(){{
  for(let r=0;r<curShape.length;r++)for(let c=0;c<curShape[r].length;c++){{
    if(curShape[r][c])board[curY+r][curX+c]=1;
  }}
  clearLines();
  newShape();draw();
}}
function clearLines(){{
  for(let r=N-1;r>=0;r--){{
    if(board[r].every(v=>v)){{
      board.splice(r,1);board.unshift(Array(N).fill(0));
      score+=100;document.getElementById('score').textContent=score;
      if(score>best){{best=score;localStorage.setItem('game{idx}',best);document.getElementById('best').textContent=best;}}
      r++;
    }}
  }}
  for(let c=N-1;c>=0;c--){{
    let full=true;
    for(let r=0;r<N;r++)if(!board[r][c]){{full=false;break;}}
    if(full){{
      for(let r=0;r<N;r++)board[r][c]=0;
      score+=50;document.getElementById('score').textContent=score;
      if(score>best){{best=score;localStorage.setItem('game{idx}',best);document.getElementById('best').textContent=best;}}
    }}
  }}
}}
function draw(){{
  ctx.clearRect(0,0,cv.width,cv.height);
  const cs=cv.width/N;
  for(let r=0;r<N;r++)for(let c=0;c<N;c++){{
    ctx.fillStyle=board[r][c]?'{color}':'#1e2248';
    ctx.fillRect(c*cs+1,r*cs+1,cs-2,cs-2);
  }}
  for(let r=0;r<curShape.length;r++)for(let c=0;c<curShape[r].length;c++){{
    if(curShape[r][c]){{
      ctx.fillStyle='#a29bfe';
      ctx.fillRect((curX+c)*cs+1,(curY+r)*cs+1,cs-2,cs-2);
    }}
  }}
}}
cv.addEventListener('touchstart',e=>{{e.preventDefault();const t=e.touches[0];swipeStart={{x:t.clientX,y:t.clientY}};}},{{passive:false}});
cv.addEventListener('touchend',e=>{{e.preventDefault();
  const t=e.changedTouches[0];
  const dx=t.clientX-swipeStart.x,dy=t.clientY-swipeStart.y;
  if(Math.abs(dx)<20&&Math.abs(dy)<20){{place();return;}}
  if(Math.abs(dx)>Math.abs(dy)){{
    if(dx>0&&canPlace(curX+1,curY,curShape))curX++;
    if(dx<0&&canPlace(curX-1,curY,curShape))curX--;
  }}else{{
    if(dy>0&&canPlace(curX,curY+1,curShape))curY++;
  }}
  draw();
}},{{passive:false}});
cv.addEventListener('click',e=>{{place();}});
function start(){{
  score=0;running=true;
  board=Array.from({{length:N}},()=>Array(N).fill(0));
  document.getElementById('score').textContent='0';
  document.getElementById('msg').classList.remove('show');
  newShape();draw();
}}
function gameOver(){{
  running=false;
  document.getElementById('msgTitle').textContent='💥 放不下了! 得分 '+score;
  document.getElementById('msg').classList.add('show');
}}
document.getElementById('startBtn').addEventListener('click',start);
newShape();draw();
"""
    return shell(name, color, emoji, desc, '', js, '滑动移动方块 · 点击/双击放置 · 填满行列消除')

# ============ 玩法引擎 6: 快速点击（连点挑战） ============
def gen_tap(idx, config):
    name = config['name']
    color = config['color']
    emoji = config['emoji']
    target = config['target']
    time_limit = config['time']
    desc = config['desc']
    
    js = f"""
const cv=document.getElementById('cv'),ctx=cv.getContext('2d');
let score=0,best=+localStorage.getItem('game{idx}')||0,running=false,timeLeft={time_limit};
let timer=null;
document.getElementById('best').textContent=best;
function resize(){{const r=cv.getBoundingClientRect();cv.width=r.width*2;cv.height=r.height*2;}}
window.addEventListener('resize',resize);resize();
function draw(){{
  ctx.clearRect(0,0,cv.width,cv.height);
  ctx.fillStyle='{color}';ctx.globalAlpha=0.08;
  ctx.beginPath();ctx.arc(cv.width/2,cv.height/2,Math.min(cv.width,cv.height)*0.42,0,Math.PI*2);ctx.fill();
  ctx.globalAlpha=1;
  ctx.fillStyle='#eef0ff';ctx.font='bold 46px sans-serif';ctx.textAlign='center';
  ctx.fillText('点击!',cv.width/2,cv.height/2-30);
  ctx.fillStyle='{color}';ctx.font='bold 72px sans-serif';
  ctx.fillText(score,cv.width/2,cv.height/2+60);
  ctx.fillStyle='#9aa0d8';ctx.font='bold 20px sans-serif';
  ctx.fillText('⏱ '+timeLeft+'s',cv.width/2,cv.height*0.12);
}}
cv.addEventListener('touchstart',e=>{{e.preventDefault();tap();}},{{passive:false}});
cv.addEventListener('click',tap);
function tap(){{
  if(!running)return;
  score++;document.getElementById('score').textContent=score;
  if(score>best){{best=score;localStorage.setItem('game{idx}',best);document.getElementById('best').textContent=best;}}
  draw();
}}
function start(){{
  score=0;timeLeft={time_limit};running=true;
  document.getElementById('score').textContent='0';
  document.getElementById('msg').classList.remove('show');
  draw();
  clearInterval(timer);timer=setInterval(()=>{{
    timeLeft--;
    if(timeLeft<=0)gameOver();
    draw();
  }},1000);
}}
function gameOver(){{
  running=false;clearInterval(timer);
  document.getElementById('msgTitle').textContent='⏰ '+score+' 次!';
  document.getElementById('msg').classList.add('show');
}}
document.getElementById('startBtn').addEventListener('click',start);
draw();
"""
    return shell(name, color, emoji, desc, '', js, f'在{time_limit}秒内尽可能多地点击 · 目标 {target} 次')

# ============ 生成 1000 款游戏 ============
print("开始批量生成 1000 款游戏...")
generated = 0
games_meta = []

# 主题库（名称、颜色、emoji、描述）
themes = [
    ('反应', ['快速反应', '闪电点击', '急速瞄准', '忍者反应', '闪电手', '极速点杀'], ['#ff7675','#e17055'], ['⚡','🎯','👆','🥊','💨','🎪']),
    ('速算', ['数字达人', '口算大师', '闪电速算', '数学挑战', '心算高手', '速算之王'], ['#55efc4','#00cec9'], ['🧮','🔢','➕','➖','✖️','🎓']),
    ('接物', ['水果接接乐', '宝藏收集', '糖果雨', '星星收集', '礼物接接', '宝石猎人'], ['#fdcb6e','#f39c12'], ['🍎','💎','🍬','⭐','🎁','💠']),
    ('记忆', ['记忆大师', '颜色记忆', '序列挑战', '西蒙说', '记忆迷宫', '脑力风暴'], ['#a29bfe','#6c5ce7'], ['🧠','🎨','🔮','🎵','🃏','💡']),
    ('消除', ['方块消除', '10x10', '宝石矩阵', '方块大师', '行列消除', '消除高手'], ['#74b9ff','#0984e3'], ['🧩','🔷','💠','🟦','📦','✨']),
    ('连点', ['连点狂魔', '手速挑战', '极速连点', '点击之王', '手指风暴', '狂点模式'], ['#fd79a8','#d63031'], ['👆','💪','⚡','🔥','🖱️','🥇']),
]

# 每个主题生成多个变体（不同难度/数量/参数）
theme_game_count = 0
for theme_idx, (theme_name, name_pool, colors, emojis) in enumerate(themes):
    for variant in range(170):  # 每主题约 167 个变体 ≈ 1000
        idx = generated + 1
        name = f"{name_pool[variant % len(name_pool)]} {['初级','进阶','高手','大师','王者','传奇','精英','挑战'][variant % 8]} {['','·','','−','·',''][variant % 6]}{'★' * (variant % 5 + 1)}"
        color = colors[variant % len(colors)]
        emoji = emojis[variant % len(emojis)]
        
        if theme_name == '反应':
            cfg = {
                'name': name, 'color': color, 'emoji': emoji,
                'speed': 1200 - (variant % 6) * 150,
                'size': 0.09 - (variant % 5) * 0.008,
                'targets': 3 + variant % 6,
                'need': 5, 'desc': f'{theme_name}类游戏 · 第{idx}款'
            }
            html = gen_reaction(idx, cfg)
            ctrl = '触屏'
        elif theme_name == '速算':
            ops = ['+','-','*']
            cfg = {
                'name': name, 'color': color, 'emoji': emoji,
                'op': ops[variant % 3],
                'max_num': 9 + (variant % 5) * 10,
                'time': 20 + (variant % 4) * 10,
                'desc': f'{theme_name}类游戏 · 第{idx}款'
            }
            html = gen_math(idx, cfg)
            ctrl = '触屏'
        elif theme_name == '接物':
            cfg = {
                'name': name, 'color': color, 'emoji': emoji,
                'speed': 0.6 + (variant % 5) * 0.25,
                'items': 8, 'bad_rate': 0.15 + (variant % 4) * 0.05,
                'desc': f'{theme_name}类游戏 · 第{idx}款'
            }
            html = gen_catch(idx, cfg)
            ctrl = '滑动'
        elif theme_name == '记忆':
            cfg = {
                'name': name, 'color': color, 'emoji': emoji,
                'rounds': 4 + variant % 9,
                'speed': 700 - (variant % 4) * 100,
                'desc': f'{theme_name}类游戏 · 第{idx}款'
            }
            html = gen_simon(idx, cfg)
            ctrl = '触屏'
        elif theme_name == '消除':
            cfg = {
                'name': name, 'color': color, 'emoji': emoji,
                'grid': 6 + variant % 5,
                'desc': f'{theme_name}类游戏 · 第{idx}款'
            }
            html = gen_block(idx, cfg)
            ctrl = '滑动'
        else:  # 连点
            cfg = {
                'name': name, 'color': color, 'emoji': emoji,
                'target': 50 + (variant % 5) * 30,
                'time': 10 + (variant % 4) * 5,
                'desc': f'{theme_name}类游戏 · 第{idx}款'
            }
            html = gen_tap(idx, cfg)
            ctrl = '触屏'
        
        fname = f"g{idx:04d}.html"
        with open(os.path.join(GAME_DIR, fname), 'w', encoding='utf-8') as f:
            f.write(html)
        
        games_meta.append({
            'id': f'g{idx:04d}',
            'name': name,
            'cat': theme_name,
            'emoji': emoji,
            'color': color,
            'desc': f'{theme_name}类小游戏，触屏即玩',
            'url': f'static/games/g{idx:04d}.html',
            'plays': f'{random.randint(1, 99)}K',
            'hot': random.random() < 0.1,
        })
        generated += 1
        if generated % 100 == 0:
            print(f"  已生成 {generated} 款...")

# 保存元数据
with open(r"D:\bai00829\gamehub\games-data.json", 'w', encoding='utf-8') as f:
    json.dump(games_meta, f, ensure_ascii=False, indent=1)

print(f"\n✅ 共生成 {generated} 款游戏")
print(f"元数据已保存: games-data.json ({os.path.getsize(r'D:\bai00829\gamehub\games-data.json')} bytes)")
