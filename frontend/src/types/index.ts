export type DocumentItem={id:string;name:string;filename:string;size_bytes:number;pages:number;chunks:number;status:string;error?:string|null;uploaded_at:string};
export type Source={document_id:string;document_name:string;page_number:number;score:number};
export type ChatResponse={conversation_id:string;answer:string;sources:Source[];retrieval:{count:number;threshold:number}};
