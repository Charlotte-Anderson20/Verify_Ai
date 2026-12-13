const API = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
export function getToken(){ if(typeof window==='undefined')return ''; return localStorage.getItem('verifyai_token')||''; }
export function setSession(token:string,user:unknown){localStorage.setItem('verifyai_token',token);localStorage.setItem('verifyai_user',JSON.stringify(user));}
export function clearSession(){localStorage.removeItem('verifyai_token');localStorage.removeItem('verifyai_user');}
export async function api<T=any>(path:string, options:RequestInit={}):Promise<T>{const headers=new Headers(options.headers);const token=getToken();if(token)headers.set('Authorization',`Bearer ${token}`);if(options.body&&!(options.body instanceof FormData))headers.set('Content-Type','application/json');const response=await fetch(`${API}${path}`,{...options,headers});if(!response.ok){let message='Something went wrong';try{const data=await response.json();message=data.detail||message;}catch{}throw new Error(message);}return response.status===204?undefined as T:response.json();}
export function apiUrl(path:string){return `${API}${path}`;}
