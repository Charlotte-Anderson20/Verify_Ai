import { z } from 'zod';
export const registerSchema=z.object({full_name:z.string().trim().min(2,'Enter at least 2 characters').max(120),email:z.string().email('Enter a valid email address'),password:z.string().min(10,'Use at least 10 characters').max(128),confirm:z.string()}).refine(v=>v.password===v.confirm,{path:['confirm'],message:'Passwords do not match'});
export const loginSchema=z.object({email:z.string().email('Enter a valid email'),password:z.string().min(1,'Password is required')});
export const verifySchema=z.object({title:z.string().trim().min(2).max(255),answer_text:z.string().trim().min(20,'Add at least 20 characters').max(30000)});
