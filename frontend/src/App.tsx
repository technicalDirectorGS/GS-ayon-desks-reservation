
import { useEffect, useState } from 'react'
import './App.css'
interface deskReservation {
  id: number,
  desk_id: string,
  user_name: string,
  date: string,
  is_remote: boolean
}

function App() {
  
  const [resevations, setReservations] = useState<deskReservation[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const fetchData = async () => {
    try {
    setLoading(true)
    const addonVersion = import.meta.env.VITE_ADDON_VERSION
    const response = await fetch(`/api/addons/desks/${addonVersion}/v1/list`)
    if (!response.ok) {
      throw new Error('Network response was not ok')
    }
    const data = await response.json()
    setReservations(data)
  }
    catch (error) {
      setError('Failed to fetch desk reservations')
    }
    finally {
      setLoading(false)
    }
  }
  useEffect(()=>{
    fetchData()

  }, [])
  return (
    <>
      {error && <div className='text-red-600 text-center'>{error}</div>}
      {loading && <div className='text-blue-600 text-center'>Loading...</div>}
      <div className='text-red-600 text-center'>super zajebisty frontend bakusia
        <div className='bg-red-600'>
          {resevations.map(r =>(
            <div key={r.id} className='w-12 h-12 bg-white border border-gray-300'>
              <span>  {r.desk_id}:{r.user_name}</span>
              <span className={`mt-2 font-semibold ${r.is_remote ? 'text-blue-500' : 'text-gray-500'}`}>
                {r.is_remote ? 'Praca zdalna' : 'W biurze'}
              </span>
              </div>
          ))}
        </div>
      </div>
    </>
  )
}

export default App
