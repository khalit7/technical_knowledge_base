const missing = found.files.filter((file, i) => !audits[i])
if (missing.length) log('No answer for: ' + missing.join(', '))
return { answers: audits.filter(Boolean), missing }
