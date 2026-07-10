import axios from 'axios'

const client = axios.create({
  baseURL: 'http://127.0.0.1:5000/api',
})

// interceptor translates old frontend paths to new backend routes
// avoids rewriting every vue component's api call
client.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  const path = config.url || ''
    const method = (config.method || 'get').toLowerCase()
  const result = translate(path, method)
  config.url = result.path
  config.method = result.method
  if (result.data !== undefined) {
      config.data = result.data
  }
  return config
}, (err) => Promise.reject(err))

function translate(path, method) {
  const m = method

  // --- Auth ---
  if (path.includes('/gateway/register/candidate')) return { path: path.replace('/gateway/register/candidate', '/v1/auth/register/student'), method: m }
  if (path.includes('/gateway/register/employer')) return { path: path.replace('/gateway/register/employer', '/v1/auth/register/company'), method: m }
  if (path.includes('/gateway/login')) return { path: path.replace('/gateway/login', '/v1/auth/login'), method: m }

  // --- Student apply (special: /candidate/jobs/X/apply -> POST /v1/students/apply) ---
  const seekerApply = path.match(/\/candidate\/jobs\/(\d+)\/apply/)
  if (seekerApply) {
      return { path: '/v1/students/submit-application', method: 'post', data: { job_id: parseInt(seekerApply[1]) } }
  }

  // --- Candidate views ---
  if (path.includes('/candidate/enrollments')) return { path: path.replace('/candidate/enrollments', '/v1/students/applications'), method: m }
  const seekerSingleJob = path.match(/\/candidate\/jobs\/(\d+)/)
  if (seekerSingleJob && m === 'get') return { path: `/v1/students/opportunity/${seekerSingleJob[1]}`, method: 'get' }
  if (path.includes('/candidate/jobs')) return { path: path.replace('/candidate/jobs', '/v1/students/opportunities'), method: m }
  if (path.includes('/candidate/')) return { path: path.replace('/candidate/', '/v1/students/'), method: m }

  // --- Employer PATCH status ---
  const empStatus = path.match(/\/employer\/applications\/(\d+)\/status/)
  if (empStatus && m === 'patch') {
    return { path: `/v1/companies/application/${empStatus[1]}`, method: 'patch' }
  }
  const empClose = path.match(/\/employer\/job\/(\d+)/)
  if (empClose && m === 'patch') {
    return { path: `/v1/companies/opportunity/${empClose[1]}`, method: 'patch' }
  }
  if (path.includes('/employer/jobs') && m === 'patch') {
    const idMatch = path.match(/\/employer\/jobs\/(\d+)/)
      if (idMatch) return { path: `/v1/companies/opportunity/${idMatch[1]}`, method: 'patch' }
  }
  if (path.includes('/employer/jobs') && path.includes('/delete')) {
    const idMatch = path.match(/\/employer\/jobs\/(\d+)\/delete/)
    if (idMatch) return { path: `/v1/companies/opportunity/${idMatch[1]}`, method: 'patch', data: { approval_status: 'frozen' } }
  }
  if ((path === '/employer/jobs' || path === '/employer/jobs/') && m === 'post') return { path: '/v1/companies/opportunities', method: 'post' }
  if (path === '/employer/jobs' || path === '/employer/jobs/') return { path: '/v1/companies/profile', method: 'get' }
  const singleJobFetch = path.match(/\/employer\/jobs\/(\d+)/)
  if (singleJobFetch && m === 'get') return { path: `/v1/companies/opportunity/${singleJobFetch[1]}`, method: 'get' }
  if (path.includes('/employer/enrollments')) return { path: path.replace('/employer/enrollments', '/v1/companies/applications'), method: m }
  if (path.includes('/employer/jobs')) return { path: path.replace('/employer/jobs', '/v1/companies/opportunities'), method: m }
  if (path.includes('/employer/placement/') && path.includes('/letter')) {
    const idMatch = path.match(/\/employer\/placement\/(\d+)\/letter/)
    if (idMatch) return { path: `/v1/companies/placement/${idMatch[1]}/letter`, method: 'get' }
  }
  if (path === '/employer/job' && m === 'post') return { path: '/v1/companies/opportunities', method: 'post' }
  if (path.includes('/employer/')) return { path: path.replace('/employer/', '/v1/companies/'), method: m }

  // --- Admin PATCH approve ---
  const adminApprove = path.match(/\/admin\/employers\/(\d+)\/approve/)
  if (adminApprove && m === 'patch') {
    return { path: `/v1/admin/firm/${adminApprove[1]}`, method: 'patch' }
  }
  const adminDeleteEmp = path.match(/\/admin\/employers\/(\d+)\/delete/)
  if (adminDeleteEmp) return { path: `/v1/admin/firm/${adminDeleteEmp[1]}/block`, method: 'patch', data: { is_suspended: true } }
  const adminRestoreEmp = path.match(/\/admin\/employers\/(\d+)\/restore/)
  if (adminRestoreEmp) return { path: `/v1/admin/firm/${adminRestoreEmp[1]}/block`, method: 'patch', data: { is_suspended: false } }
  const adminDeleteCan = path.match(/\/admin\/candidates\/(\d+)\/delete/)
  if (adminDeleteCan) return { path: `/v1/admin/seeker/${adminDeleteCan[1]}`, method: 'patch', data: { is_suspended: true } }
  const adminRestoreCan = path.match(/\/admin\/candidates\/(\d+)\/restore/)
  if (adminRestoreCan) return { path: `/v1/admin/seeker/${adminRestoreCan[1]}`, method: 'patch', data: { is_suspended: false } }
  const adminDeleteApp = path.match(/\/admin\/applications\/(\d+)\/delete/)
  if (adminDeleteApp) return { path: `/v1/admin/application/${adminDeleteApp[1]}`, method: 'patch', data: { is_suspended: true } }
  const adminDeleteJob = path.match(/\/admin\/jobs\/(\d+)\/delete/)
  if (adminDeleteJob) return { path: `/v1/admin/opportunity/${adminDeleteJob[1]}`, method: 'patch', data: { status: 'declined' } }
  const adminJobApprove = path.match(/\/admin\/jobs\/(\d+)\/approve/)
  if (adminJobApprove && m === 'patch') {
    return { path: `/v1/admin/opportunity/${adminJobApprove[1]}`, method: 'patch' }
  }
  if (path.includes('/admin/employers')) return { path: path.replace('/admin/employers', '/v1/admin/firms'), method: m }
  if (path.includes('/admin/candidates')) return { path: path.replace('/admin/candidates', '/v1/admin/seekers'), method: m }
  if (path.includes('/admin/applications')) return { path: path.replace('/admin/applications', '/v1/admin/applications'), method: m }
  if (path.includes('/admin/jobs')) return { path: path.replace('/admin/jobs', '/v1/admin/opportunities'), method: m }
  if (path.includes('/admin/stats')) return { path: path.replace('/admin/stats', '/v1/admin/stats'), method: m }
  if (path.includes('/admin/recent-activities')) return { path: path.replace('/admin/recent-activities', '/v1/admin/stats'), method: m }
  if (path.includes('/admin/')) return { path: path.replace('/admin/', '/v1/admin/'), method: m }

  return { path, method: m }
}

export default client
