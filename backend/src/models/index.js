const User = require("./User");
const Job = require("./Job");
const Skill = require("./Skill");
const JobSkill = require("./Jobskill");
const CandidateSkill = require("./Candidateskill");
const Application = require('./Application');

// User (recruiter) has many Jobs
User.hasMany(Job, { foreignKey: 'recruiter_id', as: 'jobs' });
Job.belongsTo(User, { foreignKey: 'recruiter_id', as: 'recruiter' });

// Many-to-many Job <-> Skill via JobSkill
Job.belongsToMany(Skill, { through: JobSkill, foreignKey: 'job_id', otherKey: 'skill_id', as: 'skills' });
Skill.belongsToMany(Job, { through: JobSkill, foreignKey: 'skill_id', otherKey: 'job_id', as: 'jobs' });

// Many-to-many User <-> Skill via CandidateSkill
User.belongsToMany(Skill, { through: CandidateSkill, foreignKey: 'user_id', otherKey: 'skill_id', as: 'candidateSkills' });
Skill.belongsToMany(User, { through: CandidateSkill, foreignKey: 'skill_id', otherKey: 'user_id', as: 'users' });

// Applications
User.hasMany(Application, { foreignKey: 'candidate_id', as: 'candidateApplications' });
Application.belongsTo(User, { foreignKey: 'candidate_id', as: 'candidateUser' });

Job.hasMany(Application, { foreignKey: 'job_id', as: 'jobApplications' });
Application.belongsTo(Job, { foreignKey: 'job_id', as: 'relatedJob' }); // alias unique

module.exports = { User, Job, Skill, JobSkill, CandidateSkill, Application };
