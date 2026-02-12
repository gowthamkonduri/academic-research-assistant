import { useCallback, useEffect, useRef, useState } from 'react'
import {
  AppBar,
  Box,
  CircularProgress,
  Container,
  Divider,
  IconButton,
  List,
  ListItem,
  Paper,
  Stack,
  TextField,
  Toolbar,
  Typography,
  Chip,
  Alert
} from '@mui/material'
import SendIcon from '@mui/icons-material/Send'

// --- Types ---
type ChatRole = 'user' | 'assistant'

type Citation = {
  source: string
  page_hint?: string | null
  snippet?: string
  score?: number
}

type ChatMessage = {
  id: string
  role: ChatRole
  text: string
  citations?: Citation[]
}

const API_BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

function App() {
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)
  
  // Ref for auto-scrolling
  const messagesEndRef = useRef<HTMLDivElement>(null)

  // Auto-scroll logic
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleAsk = useCallback(async () => {
    if (!question.trim() || isSubmitting) return

    const trimmed = question.trim()
    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: 'user',
      text: trimmed,
    }

    setMessages((prev) => [...prev, userMessage])
    setQuestion('')
    setIsSubmitting(true)
    setError(null)

    try {
      const response = await fetch(`${API_BASE}/query`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: trimmed }),
      })

      if (!response.ok) throw new Error(`Server Error: ${response.status}`)

      const data = await response.json()
      
      const assistantMessage: ChatMessage = {
        id: crypto.randomUUID(),
        role: 'assistant',
        text: data.answer || 'No response content.',
        citations: data.refused ? [] : (data.citations || []),
      }
      
      setMessages((prev) => [...prev, assistantMessage])
    } catch (err) {
      console.error(err)
      setError('Connection failed. Please check if the backend is running.')
    } finally {
      setIsSubmitting(false)
    }
  }, [question, isSubmitting])

  const getUniqueCitations = (citations: Citation[]) => {
    const seen = new Set<string>()
    return citations.filter((c) => {
      const key = `${c.source}-${c.page_hint}`
      if (seen.has(key)) return false
      seen.add(key)
      return true
    })
  }

  return (
    /* ROOT BOX: 
       Locked to 100vh (viewport height) to prevent whole-page overflow 
    */
    
    <Box sx={{ 
      height: '100vh', 
      display: 'flex', 
      flexDirection: 'column', 
      bgcolor: '#f0f2f5', 
      overflow: 'hidden' 
    }}>
      
      {/* FIXED HEADER */}
      <AppBar position="static" elevation={0} sx={{ bgcolor: '#fff', color: '#1a1a1a', borderBottom: '1px solid #e0e0e0' }}>
        <Toolbar>
          <Typography variant="h6" sx={{ fontWeight: 700 }}>
            MS Research Assistant
          </Typography>
        </Toolbar>
      </AppBar>

      {/*FLEXIBLE MAIN AREA */}
      <Container maxWidth="md" sx={{ 
        flexGrow: 1, 
        display: 'flex', 
        flexDirection: 'column', 
        overflow: 'hidden', // Keeps the inner content contained
        py: { xs: 1, md: 3 } 
      }}>
        
        <Paper 
          elevation={0} 
          sx={{ 
            flexGrow: 1, 
            display: 'flex', 
            flexDirection: 'column', 
            overflow: 'hidden', 
            borderRadius: 3,
            border: '1px solid #e0e0e0'
          }}
        >
          {/* SCROLLABLE MESSAGE LIST */}
          <Box sx={{ 
            flexGrow: 1, 
            overflowY: 'auto', 
            p: 3, 
            display: 'flex', 
            flexDirection: 'column' 
          }}>
            {messages.length === 0 ? (
              <Box sx={{ m: 'auto', textAlign: 'center', opacity: 0.5 }}>
                <Typography variant="h5">How can I help with your MS research?</Typography>
                <Typography variant="body2">Ask about clinical trials, symptoms, or treatments.</Typography>
              </Box>
            ) : (
              <List sx={{ width: '100%', p: 0 }}>
                {messages.map((msg) => (
                  <ListItem 
                    key={msg.id} 
                    sx={{ 
                      flexDirection: 'column', 
                      alignItems: msg.role === 'user' ? 'flex-end' : 'flex-start',
                      px: 0, 
                      py: 1.5 
                    }}
                  >
                    <Box
                      sx={{
                        maxWidth: '85%',
                        bgcolor: msg.role === 'user' ? 'primary.main' : '#ffffff',
                        color: msg.role === 'user' ? '#fff' : '#1a1a1a',
                        borderRadius: msg.role === 'user' ? '18px 18px 2px 18px' : '18px 18px 18px 2px',
                        p: 2,
                        boxShadow: msg.role === 'assistant' ? '0 2px 5px rgba(0,0,0,0.05)' : 'none',
                        border: msg.role === 'assistant' ? '1px solid #eee' : 'none'
                      }}
                    >
                      <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap', lineHeight: 1.6 }}>
                        {msg.text}
                      </Typography>
                    </Box>

                    {msg.citations && msg.citations.length > 0 && (
                      <Stack direction="row" spacing={1} flexWrap="wrap" sx={{ mt: 1, px: 1 }}>
                        {getUniqueCitations(msg.citations).map((c, idx) => (
                          <Chip
                            key={idx}
                            label={`${c.source} ${c.page_hint ? `(p.${c.page_hint})` : ''}`}
                            size="small"
                            sx={{ fontSize: '0.7rem', height: 24, bgcolor: '#e3f2fd', color: '#1976d2', border: 'none' }}
                          />
                        ))}
                      </Stack>
                    )}
                  </ListItem>
                ))}
                {/* Dummy div to anchor scroll to bottom */}
                <div ref={messagesEndRef} />
              </List>
            )}
          </Box>

          <Divider />

          {/* FIXED INPUT AREA */}
          <Box component="form" onSubmit={(e) => { e.preventDefault(); handleAsk() }} sx={{ p: 2, bgcolor: '#fff' }}>
            {error && <Alert severity="error" sx={{ mb: 2, borderRadius: 2 }}>{error}</Alert>}
            
            <Stack direction="row" spacing={1}>
              <TextField
                fullWidth
                placeholder="Type your question..."
                variant="outlined"
                size="small"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                disabled={isSubmitting}
                autoComplete="off"
                sx={{ '& .MuiOutlinedInput-root': { borderRadius: 10, px: 1 } }}
              />
              <IconButton 
                type="submit" 
                color="primary" 
                disabled={isSubmitting || !question.trim()}
                sx={{ 
                  bgcolor: 'primary.main', 
                  color: 'white', 
                  '&:hover': { bgcolor: 'primary.dark' },
                  '&.Mui-disabled': { bgcolor: '#eee' }
                }}
              >
                {isSubmitting ? <CircularProgress size={24} color="inherit" /> : <SendIcon size={20} />}
              </IconButton>
            </Stack>
          </Box>
        </Paper>
      </Container>
    </Box>
  )
}

export default App