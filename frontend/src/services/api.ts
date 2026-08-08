import type {ChatResponse,DocumentItem} from '../types';
const API='http://localhost:8000';
export async function getDocuments():Promise<DocumentItem[]>{const r=await fetch(`${API}/api/documents`);if(!r.ok)throw new Error('Failed to load documents');return r.json()}
export async function uploadDocument(file:File):Promise<DocumentItem>{const f=new FormData();f.append('file',file);const r=await fetch(`${API}/api/documents/upload`,{method:'POST',body:f});if(!r.ok)throw new Error((await r.json()).detail||'Upload failed');return r.json()}
export async function deleteDocument(id:string){const r=await fetch(`${API}/api/documents/${id}`,{method:'DELETE'});if(!r.ok)throw new Error('Delete failed')}
export async function askQuestion(question:string,documentIds:string[],conversationId?:string):Promise<ChatResponse>{const r=await fetch(`${API}/api/chat`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question,document_ids:documentIds,conversation_id:conversationId})});if(!r.ok)throw new Error((await r.json()).detail||'Chat failed');return r.json()}
export const fileUrl=(id:string)=>`${API}/api/documents/${id}/file`;
