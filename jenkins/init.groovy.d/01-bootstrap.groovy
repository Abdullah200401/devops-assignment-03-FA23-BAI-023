import jenkins.model.Jenkins
import hudson.model.Node
import hudson.security.*
import hudson.slaves.DumbSlave
import hudson.slaves.JNLPLauncher
import hudson.slaves.RetentionStrategy
import jenkins.install.InstallState

// Local-lab bootstrap for DevOps Assignment 03.
// Creates the admin account, skips the setup wizard, disables the built-in
// executors and registers the dedicated Linux build agent.

def instance = Jenkins.get()

def privateRealm = new HudsonPrivateSecurityRealm(false)
try {
    if (privateRealm.getUser("admin") == null) {
        privateRealm.createAccount("admin", "admin123")
    }
} catch (Exception ignored) {
    privateRealm.createAccount("admin", "admin123")
}
instance.setSecurityRealm(privateRealm)

def strategy = new FullControlOnceLoggedInAuthorizationStrategy()
strategy.setAllowAnonymousRead(false)
instance.setAuthorizationStrategy(strategy)

if (!instance.getInstallState().isSetupComplete()) {
    instance.setInstallState(InstallState.INITIAL_SETUP_COMPLETED)
}

// Everything must build on the agent, not on the controller.
instance.setNumExecutors(0)
instance.setLabelString("controller")
instance.save()

def nodeName = "fa23bai023-agent"
def existing = instance.getNode(nodeName)
if (existing == null) {
    def agent = new DumbSlave(
        nodeName,
        "/home/jenkins/agent",
        new JNLPLauncher(false)
    )
    agent.setNumExecutors(1)
    agent.setLabelString("fa23bai023-agent")
    agent.setMode(Node.Mode.NORMAL)
    agent.setRetentionStrategy(new RetentionStrategy.Always())
    instance.addNode(agent)
    instance.save()

    def secret = agent.getComputer().getJnlpMac()
    new File(instance.getRootDir(), "agent-secret.txt").text = secret
    println("BOOTSTRAP: build agent " + nodeName + " registered")
} else {
    def secret = existing.getComputer().getJnlpMac()
    new File(instance.getRootDir(), "agent-secret.txt").text = secret
}

println("BOOTSTRAP: admin user ready, setup wizard skipped, 0 controller executors")
