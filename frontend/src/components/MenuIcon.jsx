const PATHS = {
  '/': 'M4 13h6V4H4zm0 7h6v-5H4zm8 0h8v-9h-8zm0-16v5h8V4z',
  '/courses': 'M4 4h7v15H4zm9 0h7v15h-7zM3 20h18v1.5H3z',
  '/sections': 'M8 11a3 3 0 1 0 0-6 3 3 0 0 0 0 6zm8 0a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM2 19c0-4 2.500-6 6-6s6 2 6 6zm13.500 0H22c0-4-2.500-6-6-6-.8 0-1.500.1-2.200.4 1.200 1.300 1.700 3.200 1.700 5.600z',
  '/questions': 'M4 3h16v14h-7l-5 4v-4H4zm3 4v1.800h10V7zm0 4v1.800h7V11z',
  '/programs': 'M9 2h6v2h4v18H5V4h4zm-1.500 7v1.800h9V9zm0 4v1.800h9V13zm0 4v1.800h6V17z',
  '/lecturers': 'M12 11.500a4.500 4.500 0 1 0 0-9 4.500 4.500 0 0 0 0 9zM3.500 21c0-5 3.500-7.500 8.500-7.500s8.500 2.500 8.500 7.500z',
  '/pi-plans': 'M7 2h2v2h6V2h2v2h4v17H3V4h4zM5 9v10h14V9z',
  '/plo-summary': 'M3 20h18v1.800H3zM4.500 11h3.500v8H4.500zM10.200 4h3.600v15h-3.600zM16 8h3.500v11H16z',
  '/system': 'M9.500 16.500H7a4.500 4.500 0 0 1 0-9h2.500V10H7a2 2 0 0 0 0 4h2.500zm5 0V14H17a2 2 0 0 0 0-4h-2.500V7.500H17a4.500 4.500 0 0 1 0 9zM8 11h8v2H8z',
  '/huong-dan': 'M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm-1 15.500v-2.300h2.200v2.300zm0-4c0-2.700 2.700-2.700 2.700-4.300 0-.9-.7-1.500-1.700-1.500s-1.800.6-1.900 1.800H8c.1-2.400 1.700-3.800 4-3.800s4 1.300 4 3.400c0 2.500-2.800 2.700-2.800 4.400z',
}

export default function MenuIcon({ to }) {
  return <svg className="pnav-ic" viewBox="0 0 24 24" width="20" height="20" fill="currentColor" fillRule="evenodd" aria-hidden="true"><path d={PATHS[to] || PATHS['/programs']} /></svg>
}
