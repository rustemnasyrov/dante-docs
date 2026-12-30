// Показательные данные для автономной съёмки интерфейса Coach 0.5.0.
// Здесь нет доступа к Tauri, тренажёрам или рабочему журналу.
const names=['Орлов Антон','Ветров Максим','Поляков Иван','Лавров Пётр'];
const people=names.map((full_name,i)=>({id:i+1, full_name,group_name:'Учебная группа',sex:'male',mass_kg:78+i,height_cm:184+i, birth_year:2001+i, hr_max:194, hr_rest:54,archived:false}));
const mac=i=>'02:00:00:00:00:0'+(i+1);
const crew={id:1,name:'Четвёрка',boat_type:'4-',members:people.map((a,i)=>({athlete_id:a.id,mac:mac(i),side:i%2?'right':'left',seat:i+1}))};
const binds=people.map((a,i)=>({mac:mac(i),athlete_name:a.full_name,athlete_id:a.id}));
const nums=n=>Array.from({length:n},(_,i)=>i);
const rows=nums(14).map(i=>{
 const power=262+i*4+10*Math.sin(i*1.6), duration=447-i*2+Math.round(4*Math.sin(i));
 return {id:i+1,mac:mac(0),athlete_name:names[0],athlete_id:1,track_number:1,group_number:1,kind:'workout',status:'finished',distance_m:2000,strokes:200,
 started_at:new Date(Date.UTC(2026,8,2+i*8,7)).toISOString(),duration_s:duration,avg_power_2000_w:power,avg_power_w:power,w_per_kg:power/78,avg_heart_rate:164,hr_max:179,split_powers_w:[power+8,power+1,power-12,power+3]}
}).reverse();
const w=rows[0],stats={},n=w.duration_s;
for(const [k,f] of Object.entries({state:i=>i===n?'finished':'active',distance:i=>2000*i/n,t:i=>i,speed:i=>2000/n+0.07*Math.sin(i*.05),spm:i=>29+Math.sin(i*.08),interval:i=>0,hr:i=>Math.round(168-50*Math.exp(-i/40)+i*.02),work:i=>i*w.avg_power_w}))stats[k]=nums(n+1).map(f);
const strokes=nums(200).map(i=>{
 const len=146+5*Math.sin(i/9)-0.07*i;
 const curve=nums(41).map(j=>{const x=j/40; const y=Math.sin(Math.PI*x)**1.1*(1.3-.75*x)*(.98+.07*Math.sin(i/5)-i/1500);return [x*len,670*y,1020*y]});
 return {curve,num:i+1,t:(i+1)*n/200,length_cm:len,cycle_time_s:n/200,power_w:310+12*Math.sin(i/6),rhythm_pct:39+Math.sin(i/6),effective_length_cm:len*.76}
});
const devices=people.map((a,i)=>({mac:mac(i).split(':').map(x=>parseInt(x,16)),ip:'192.168.10.'+(101+i),connected:{
 session_status:{Active:a.mass_kg},session_id:a.id,session_ack:{name:names[i].split(' ')[0].toUpperCase()+' '+names[i].split(' ')[1][0]+'.',mass_kg:a.mass_kg},
 load_position:4+i,track_number:i+1,group_number:1,protocol_version:[4,5],cur_state:{WorkoutActive:{intervals:[{DistanceMeters:2000}]}},completed_intervals:[],
 workout_stats:{cur_hpm:161+i*3,cur_strokes_per_min:29+i%2,workout_duration:125,total_work:[321,304,298,309][i]*125,current_speed:4.7-i*.04,workout_distance:584-i*4,interval_state:{Active:{distance:584-i*4,time_s:125,strokes:60,total_work:125*[321,304,298,309][i]}},cur_interval:0,workout_strokes:60},}}));
window.live=false;
window.__TAURI_INTERNALS__={transformCallback:()=>1,unregisterCallback:()=>{},invoke:async(cmd,args)=>({
 get_websocket_state:{connected:false},list_athletes:people,list_crews:[crew],get_athlete_bindings:binds,list_workouts:rows,get_workout_review:{summary:w,stats,strokes,intervals:[]},
 list_athlete_references:[],get_devices:window.live?devices.map((d,i)=>i===0&&window.pending?{...d,connected:{...d.connected,session_status:{Active:72}}}:d):[],get_connection_mode_state:{wifi_enabled:true},get_storage_info:{},get_norms:null
})[cmd]};
const api=window.__TAURI_INTERNALS__,reply=api.invoke, callbacks=[],handlers=[];
api.transformCallback=f=>callbacks.push(f)-1;
api.invoke=async (cmd,args)=>{
 if(cmd==='plugin:event|listen' && args.event==='connection-event')handlers.push(callbacks[args.handler]);
 return reply(cmd,args)
};
window.row=()=>{
const updates=devices.flatMap((d,i)=>strokes.slice(0,12).map((s,k)=>({mac:d.mac,stroke_num:k+1,stroke_length:s.length_cm-i*4,stroke_work:620,peak_force:665,stroke_avg_power:738,stroke_avg_force:440,metrics:{cycle_power_w:310+i,cycle_time_s:2.1},profile:{points:s.curve.map(([x,f,p])=>({stroke_length_cm:x*(1-.03*i),force:f,instantaneous_power:p*(1-.05*i)}))}})));
handlers.forEach(h=>h({payload:{type:'BatchedStrokes',updates}}))
};
