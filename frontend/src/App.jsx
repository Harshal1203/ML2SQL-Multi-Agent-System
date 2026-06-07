import { useState } from 'react'
import axios from 'axios'
import { Send, Database, CheckCircle, Edit2 } from 'lucide-react'

// Set this to your FastAPI backend URL
const API_URL = "http://localhost:8000/api"
const SESSION_ID = "hackathon_demo_user" // Hardcoded for demo purposes

export default function App() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState("")
  const [dataset, setDataset] = useState("superhero")
  const [isLoading, setIsLoading] = useState(false)

  const sendMessage = async (e) => {
    e.preventDefault()
    if (!input.trim()) return

    const userMsg = { role: "user", content: input }
    setMessages((prev) => [...prev, userMsg])
    setInput("")
    setIsLoading(true)

    try {
      const response = await axios.post(`${API_URL}/chat`, {
        session_id: SESSION_ID,
        dataset: dataset,
        question: userMsg.content
      })

      const botMsg = {
        role: "assistant",
        question: userMsg.content,
        sql: response.data.generated_sql,
        data: response.data.data,
        error: response.data.error,
        approved: false
      }
      setMessages((prev) => [...prev, botMsg])
    } catch (error) {
      setMessages((prev) => [...prev, { role: "assistant", error: "Failed to connect to the server." }])
    } finally {
      setIsLoading(false)
    }
  }

  const approveQuery = async (index, question, sql) => {
    try {
      await axios.post(`${API_URL}/feedback`, {
        natural_language_question: question,
        sql_query: sql,
        is_approved: true
      })
      
      // Update UI to show it was approved
      setMessages((prev) => {
        const newMsgs = [...prev]
        newMsgs[index].approved = true
        return newMsgs
      })
      alert("Query saved to Knowledge Base!")
    } catch (error) {
      alert("Failed to save query.")
    }
  }

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-slate-900 text-white p-4 flex justify-between items-center shadow-md">
        <h1 className="text-xl font-bold flex items-center gap-2">
          <Database className="w-6 h-6" /> NL2SQL Agentic System
        </h1>
        <div className="flex items-center gap-2">
          <label className="text-sm text-slate-300">Active Dataset:</label>
          <select 
            className="bg-slate-800 border border-slate-600 rounded p-1 px-2 text-sm"
            value={dataset}
            onChange={(e) => setDataset(e.target.value)}
          >
            <option value="superhero">Superhero DB</option>
            <option value="public">Public (Default)</option>
            {/* Add more datasets here as you onboard them */}
          </select>
        </div>
      </header>

      {/* Chat Area */}
      <main className="flex-1 overflow-y-auto p-4 sm:p-8 flex flex-col gap-6">
        {messages.length === 0 && (
          <div className="text-center text-gray-400 mt-20">
            <h2 className="text-2xl font-semibold mb-2">Hello! I am your AI Database Expert.</h2>
            <p>Ask me a question about the active dataset to get started.</p>
          </div>
        )}

        {messages.map((msg, idx) => (
          <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-3xl rounded-xl p-4 shadow-sm ${msg.role === 'user' ? 'bg-blue-600 text-white' : 'bg-white border border-gray-200'}`}>
              {/* User Message */}
              {msg.role === 'user' && <p>{msg.content}</p>}

              {/* Assistant Message */}
              {msg.role === 'assistant' && (
                <div className="flex flex-col gap-4 text-gray-800">
                  {msg.error ? (
                    <div className="bg-red-50 text-red-700 p-3 rounded border border-red-200">
                      <strong>Error:</strong> {msg.error}
                    </div>
                  ) : (
                    <>
                      {/* SQL Code Block */}
                      <div>
                        <p className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-1">Generated SQL</p>
                        <div className="bg-slate-900 text-green-400 p-3 rounded-md font-mono text-sm overflow-x-auto relative">
                          <pre>{msg.sql}</pre>
                        </div>
                      </div>

                      {/* Human in the loop - Approval */}
                      <div className="flex items-center gap-2">
                        <button 
                          onClick={() => approveQuery(idx, msg.question, msg.sql)}
                          disabled={msg.approved}
                          className={`flex items-center gap-1 text-sm px-3 py-1.5 rounded transition-colors ${msg.approved ? 'bg-green-100 text-green-700 cursor-not-allowed' : 'bg-slate-100 hover:bg-slate-200 text-slate-700'}`}
                        >
                          {msg.approved ? <CheckCircle className="w-4 h-4" /> : <Edit2 className="w-4 h-4" />}
                          {msg.approved ? 'Approved & Saved to Knowledge Base' : 'Approve Query'}
                        </button>
                      </div>

                      {/* Data Results */}
                      {msg.data && msg.data.length > 0 && (
                        <div>
                           <p className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-1">Results ({msg.data.length} rows)</p>
                           <div className="overflow-x-auto border rounded-md">
                             <table className="min-w-full divide-y divide-gray-200 text-sm">
                               <thead className="bg-gray-50">
                                 <tr>
                                   {Object.keys(msg.data[0]).map((key) => (
                                     <th key={key} className="px-3 py-2 text-left font-medium text-gray-500 uppercase">{key}</th>
                                   ))}
                                 </tr>
                               </thead>
                               <tbody className="bg-white divide-y divide-gray-200">
                                 {msg.data.slice(0, 5).map((row, rIdx) => (
                                   <tr key={rIdx}>
                                     {Object.values(row).map((val, vIdx) => (
                                       <td key={vIdx} className="px-3 py-2 whitespace-nowrap text-gray-700">{val !== null ? val.toString() : 'NULL'}</td>
                                     ))}
                                   </tr>
                                 ))}
                               </tbody>
                             </table>
                             {msg.data.length > 5 && <div className="text-center text-xs text-gray-500 p-2 bg-gray-50">Showing top 5 rows...</div>}
                           </div>
                        </div>
                      )}
                    </>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="flex justify-start">
            <div className="bg-white border border-gray-200 rounded-xl p-4 shadow-sm animate-pulse flex gap-2 items-center">
              <div className="w-2 h-2 bg-blue-600 rounded-full animate-bounce"></div>
              <div className="w-2 h-2 bg-blue-600 rounded-full animate-bounce delay-75"></div>
              <div className="w-2 h-2 bg-blue-600 rounded-full animate-bounce delay-150"></div>
              <span className="text-sm text-gray-500 ml-2">Agents are thinking...</span>
            </div>
          </div>
        )}
      </main>

      {/* Input Area */}
      <footer className="bg-white border-t p-4 sm:p-6">
        <form onSubmit={sendMessage} className="max-w-4xl mx-auto flex gap-3">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="e.g., Which superheroes have an alignment of Good?"
            className="flex-1 p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 shadow-sm"
            disabled={isLoading}
          />
          <button 
            type="submit" 
            disabled={isLoading || !input.trim()}
            className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center"
          >
            <Send className="w-5 h-5" />
          </button>
        </form>
      </footer>
    </div>
  )
}