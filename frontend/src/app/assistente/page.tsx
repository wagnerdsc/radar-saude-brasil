'use client';

import { useState, useRef, useEffect } from 'react';
import { perguntarAssistente } from '@/lib/api';
import { Send, Bot, User } from 'lucide-react';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  fontes?: string[];
}

const SUGESTOES = [
  'Como está o risco de dengue em Goiânia?',
  'Quais cidades de Goiás estão em situação crítica?',
  'Quais cuidados devo tomar esta semana?',
  'Por que o risco aumentou?',
];

export default function AssistentePage() {
  const [messages, setMessages] = useState<Message[]>([
    { role: 'assistant', content: 'Olá! Sou o assistente do Radar Saúde Brasil. Pergunte sobre riscos de saúde pública na sua cidade.' },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: 'smooth' }); }, [messages]);

  const send = async (text: string) => {
    if (!text.trim() || loading) return;
    setMessages(prev => [...prev, { role: 'user', content: text }]);
    setInput('');
    setLoading(true);
    try {
      const res = await perguntarAssistente(text);
      setMessages(prev => [...prev, { role: 'assistant', content: res.resposta, fontes: res.fontes }]);
    } catch {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Desculpe, não foi possível processar sua pergunta. Verifique se a API está rodando.' }]);
    }
    setLoading(false);
  };

  return (
    <div className="max-w-3xl mx-auto px-4 py-10 flex flex-col" style={{ minHeight: 'calc(100vh - 200px)' }}>
      <h1 className="font-display text-3xl font-bold mb-2">Assistente Cidadão</h1>
      <p className="text-slate-600 mb-6">Pergunte sobre riscos epidemiológicos em linguagem simples.</p>

      <div className="flex-1 bg-white rounded-2xl border shadow-sm flex flex-col overflow-hidden">
        <div className="flex-1 overflow-y-auto p-6 space-y-4" style={{ maxHeight: '500px' }}>
          {messages.map((m, i) => (
            <div key={i} className={`flex gap-3 ${m.role === 'user' ? 'flex-row-reverse' : ''}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 ${m.role === 'user' ? 'bg-radar-600' : 'bg-slate-100'}`}>
                {m.role === 'user' ? <User className="w-4 h-4 text-white" /> : <Bot className="w-4 h-4 text-slate-600" />}
              </div>
              <div className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm ${m.role === 'user' ? 'bg-radar-600 text-white' : 'bg-slate-50 text-slate-800'}`}>
                <p className="whitespace-pre-wrap">{m.content}</p>
                {m.fontes && m.fontes.length > 0 && (
                  <p className="text-xs mt-2 opacity-60">Fontes: {m.fontes.join(', ')}</p>
                )}
              </div>
            </div>
          ))}
          {loading && <p className="text-sm text-slate-400 animate-pulse">Analisando dados...</p>}
          <div ref={bottomRef} />
        </div>

        <div className="p-4 border-t bg-slate-50">
          <div className="flex flex-wrap gap-2 mb-3">
            {SUGESTOES.map(s => (
              <button key={s} onClick={() => send(s)} className="text-xs bg-white border rounded-full px-3 py-1 hover:bg-radar-50 transition">
                {s}
              </button>
            ))}
          </div>
          <form onSubmit={e => { e.preventDefault(); send(input); }} className="flex gap-2">
            <input
              value={input}
              onChange={e => setInput(e.target.value)}
              placeholder="Digite sua pergunta..."
              className="flex-1 px-4 py-2 rounded-xl border focus:outline-none focus:ring-2 focus:ring-radar-500"
            />
            <button type="submit" disabled={loading} className="bg-radar-600 text-white px-4 py-2 rounded-xl hover:bg-radar-700 transition disabled:opacity-50">
              <Send className="w-5 h-5" />
            </button>
          </form>
        </div>
      </div>

      <p className="text-xs text-slate-400 mt-4">
        Este assistente não faz diagnóstico médico. Em caso de sintomas graves, procure um serviço de saúde.
      </p>
    </div>
  );
}
