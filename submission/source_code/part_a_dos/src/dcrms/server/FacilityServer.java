package dcrms.server;

import dcrms.common.FacilityReservationService;

import java.rmi.registry.LocateRegistry;
import java.rmi.registry.Registry;

/**
 * Starts the Java RMI registry and binds the FacilityServiceImpl remote object.
 * Supports optional CLI flags: --host <ip_or_hostname> --port <rmi_port>
 */
public class FacilityServer {

    public static void main(String[] args) {
        String host = "127.0.0.1";
        int port = 1099;

        for (int i = 0; i < args.length; i++) {
            if ("--host".equals(args[i]) && i + 1 < args.length) {
                host = args[++i];
            } else if ("--port".equals(args[i]) && i + 1 < args.length) {
                port = Integer.parseInt(args[++i]);
            }
        }

        try {
            // Ensure exported remote stubs advertise the configured network address.
            System.setProperty("java.rmi.server.hostname", host);

            FacilityReservationService service = new FacilityServiceImpl();
            Registry registry = LocateRegistry.createRegistry(port);
            registry.rebind(FacilityReservationService.SERVICE_NAME, service);

            System.out.println("============================================================");
            System.out.println(" DCRMS Part A: Distributed Object System (Java RMI Server)");
            System.out.println("============================================================");
            System.out.println(" RMI Registry Host : " + host);
            System.out.println(" RMI Registry Port : " + port);
            System.out.println(" Bound Service Name: " + FacilityReservationService.SERVICE_NAME);
            System.out.println(" Status            : READY (Press Ctrl+C to stop)");
            System.out.println("============================================================");

            // Keep main thread alive cleanly while RMI daemon threads serve requests.
            Object keepAlive = new Object();
            synchronized (keepAlive) {
                keepAlive.wait();
            }
        } catch (InterruptedException ie) {
            Thread.currentThread().interrupt();
            System.out.println("[DOS-Server] Server interrupted and shutting down.");
        } catch (Exception e) {
            System.err.println("[DOS-Server] Failed to start RMI server: " + e.getMessage());
            e.printStackTrace();
            System.exit(1);
        }
    }
}
