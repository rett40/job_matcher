const app = require('./app');
const { sequelize } = require('./utils/db');
const dotenv = require('dotenv');


dotenv.config();


const PORT = process.env.PORT || 4000;


async function start() {
try {
await sequelize.authenticate();
console.log('✅ Database connected');
// For development only. In production use migrations.
await sequelize.sync();


app.listen(PORT, () => console.log(`🚀 Server running on http://localhost:${PORT}`));
} catch (err) {
console.error('Failed to start server:', err);
process.exit(1);
}
}


start();