import type { Config } from 'tailwindcss';
const config: Config = { content: ['./app/**/*.{js,ts,jsx,tsx,mdx}','./components/**/*.{js,ts,jsx,tsx,mdx}'], theme: { extend: { colors: { ink:'#172B4D', brand:'#426BDF', mint:'#DFF7EF', canvas:'#F6F8FC' }, boxShadow: { soft:'0 12px 40px rgba(25,45,90,.07)' } } }, plugins: [] };
export default config;
