// Optional same-origin Cloudflare Worker. Bind DB to D1 and route only the configured POST URL.
export default {
  async fetch(request,env){
    if(request.method!=='POST'||request.headers.get('origin')!==new URL(request.url).origin)return new Response(null,{status:403});
    if(!request.headers.get('content-type')?.startsWith('text/plain'))return new Response(null,{status:415});
    const raw=await request.text();
    if(raw.length>600)return new Response(null,{status:413});
    let record;try{record=JSON.parse(raw);}catch{return new Response(null,{status:400});}
    const {type,path,detail}=record||{};
    const route=/^\/(?:[a-z0-9-]+\/)*$/;
    if(typeof path!=='string'||path.length>160||!route.test(path)||typeof detail!=='string'||detail.length>180)return new Response(null,{status:400});
    const valid=type==='page' && (detail===''||route.test(detail)) ||
      ['return_visit','first_visit'].includes(type) && detail==='' ||
      type==='outbound' && ['Spotify','Apple Music','YouTube','elasticStage'].includes(detail) ||
      type==='discovery' && path.startsWith('/codex/') && route.test(detail) && /^\/(music|lyrics|cinema)\//.test(detail) ||
      type==='download' && /^\/assets\/[a-z0-9-]+\.(webp|jpg|png)$/.test(detail);
    if(!valid)return new Response(null,{status:400});
    await env.DB.prepare('INSERT INTO counts(day,type,path,detail,n) VALUES(date(\'now\'),?,?,?,1) ON CONFLICT(day,type,path,detail) DO UPDATE SET n=n+1').bind(type,path,detail).run();
    return new Response(null,{status:204});
  }
};
