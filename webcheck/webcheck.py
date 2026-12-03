def checkwebsite(url): #pings website to check if it is reachable
    import requests
    if "://" not in url:
        url = "https://" + url.split("@")[-1]  # bare host, or the domain part of an email
    try:
        response = requests.get(url)
        if response.status_code == 200:
            return f"Website {url} is reachable."
        else:
            return f"Website {url} returned status code {response.status_code}."
    except requests.exceptions.RequestException as e:
        return f"An error occurred while trying to reach {url}: {e}"

def certificatecheck(url): #checks if the website has a valid SSL certificate
    from check_cert import check_certificate
    try:
        info = check_certificate(url)   # a URL or a bare host name both work
    except ValueError as e:
        print("Could not check certificate:", e)
        return
    print(f"Certificate for {info['host']}:{info['port']}")
    if not info["valid"]:
        print("  Bad certificate:", info["error"])
        return
    subject, issuer, san = info["subject"], info["issuer"], info["san"]
    print("  Valid:        yes")
    print("  Issued to:   ", subject.get("commonName"), "/", subject.get("organizationName", "-"))
    print("  Issued by:   ", issuer.get("organizationName", "-"), "/", issuer.get("commonName", "-"))
    print("  Serial no.:  ", info["serial_number"])
    print("  Valid from:  ", info["not_before"])
    print("  Expires:     ", info["not_after"], f"({info['days_remaining']} days left)")
    if info["days_remaining"] < 30:
        print("  WARNING: certificate expires in under 30 days")
    print("  TLS version: ", info["tls_version"])
    print("  Alt names:   ", ", ".join(san[:5]) + (f" ... (+{len(san) - 5} more)" if len(san) > 5 else ""))

def uppercase(url): #converts the url to uppercase for manual checking
    return url.upper()

def breakdown(url): #breaks down the url into individual characters and checks if they are regular url/email characters
    urlarray = []
    count=0
    for char in url:
        urlarray.append(char)
    for i in range(len(urlarray)):
        if urlarray[i] not in ["@", "-", ".", "/", ":", "a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z", "1", "2", "3", "4", "5", "6", "7", "8", "9", "0"]:
            print(f"Character {i} is not a regular url character: {urlarray[i]}")
            count=1
    if count==0:
        print("All characters are regular url/email characters.")

def main(): #main function that runs the program
    url = input("Enter the website URL/email to check: ")
    print("Uppercase:", uppercase(url))
    result = checkwebsite(url)
    breakdown(url)
    print(result)
    certificatecheck(url)

if __name__ == "__main__":
    main()