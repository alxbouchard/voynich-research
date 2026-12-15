package org.cryptool.ctts.cryptanalysis;

import org.cryptool.ctts.grams.*;
import org.cryptool.ctts.util.Token;
import java.util.*;
import java.nio.file.*;
import java.lang.reflect.*;

/** Offline wrapper; never opens truth files. Parameters and ciphertext only. */
public class AuditHarness {
    public static void main(String[] args) throws Exception {
        // reference LANG OUTDIR | solve LANG H CIPHER SEED CYCLES ROUNDS OUT
        String mode=args[0]; Language lang=Language.valueOf(args[1]);
        CryptanalysisParameters parameters=new CryptanalysisParameters(lang);
        parameters.ignoreCurrentKey=true; parameters.minCount=1; parameters.ngrams=5;
        parameters.readTokens();
        parameters.referenceSequences();
        ArrayList<String> pList=new ArrayList<>(new TreeSet<>(parameters.referenceTokens.stream().map(t -> t.p).toList()));
        for(Token t:parameters.referenceTokens) t.cIndex=pList.indexOf(t.p);
        int[] counts=new int[pList.size()];
        for(Token t:parameters.referenceTokens) counts[t.cIndex]++;
        ArrayList<Integer> sorted=new ArrayList<>();
        for(int i=0;i<pList.size();i++) sorted.add(i);
        sorted.sort((a,b) -> {
            boolean av="aeiouv".contains(pList.get(a)), bv="aeiouv".contains(pList.get(b));
            return av==bv ? counts[b]-counts[a] : (av ? -1 : 1);
        });
        Field tableField=Cryptanalysis.class.getDeclaredField("MAX_HOMOPHONE_GROUP_SIZE");
        tableField.setAccessible(true);int[][] table=(int[][])tableField.get(null);
        if(mode.equals("reference")) {
            Path out=Path.of(args[2]);Files.createDirectories(out);
            StringBuilder text=new StringBuilder();for(Token t:parameters.referenceTokens) text.append(t.p);
            Files.writeString(out.resolve(args[1].toLowerCase()+"_reference.txt"),text);
            StringBuilder info=new StringBuilder("letter\tcount\tcapacity1\tcapacity3\n");
            int[][] capacities=new int[2][pList.size()];
            for(int q=0;q<2;q++) {int max=q==0?1:3, index=0;
                for(int h=max;h>0;h--) for(int n=0;n<table[max][h] && index<pList.size();n++) capacities[q][sorted.get(index++)]=h;
            }
            for(int p=0;p<pList.size();p++) info.append(pList.get(p)).append('\t').append(counts[p]).append('\t').append(capacities[0][p]).append('\t').append(capacities[1][p]).append('\n');
            Files.writeString(out.resolve(args[1].toLowerCase()+"_reference.tsv"),info);
            return;
        }
        if(!mode.equals("solve")) throw new IllegalArgumentException(mode);
        int max=Integer.parseInt(args[2]);if(max<1||max>7) throw new IllegalArgumentException("capacity");
        parameters.maxHomophones=max;
        String[] tokens=Files.readString(Path.of(args[3])).trim().split("\\s+");
        ArrayList<String> cList=new ArrayList<>(new TreeSet<>(Arrays.asList(tokens)));
        if(cList.size()>Cryptanalysis.assignable(parameters,pList.size())) throw new IllegalArgumentException("too many symbols");
        int[] cipher=new int[tokens.length];ArrayList<Token> ct=new ArrayList<>();
        for(int i=0;i<tokens.length;i++) {cipher[i]=cList.indexOf(tokens[i]);Token t=new Token(Token.Type.HOMOPHONE,tokens[i]);t.cIndex=cipher[i];ct.add(t);}
        int[] capacities=new int[pList.size()];int index=0;
        for(int h=max;h>0;h--) for(int n=0;n<table[max][h]&&index<pList.size();n++) capacities[sorted.get(index++)]=h;
        int[] forced=new int[cList.size()];Arrays.fill(forced,-1);
        double[] stats=Ngrams5.stats(parameters.referenceTokens,pList.size(),parameters.removeSpaces);
        long seed=Long.parseLong(args[4]);int cycles=Integer.parseInt(args[5]),rounds=Integer.parseInt(args[6]);
        Cryptanalysis.auditRandom=new Random(seed);Cryptanalysis.auditCycles=cycles;Cryptanalysis.auditBest=null;
        Cryptanalysis.auditEvaluations=0;Cryptanalysis.bestOverall=-Double.MAX_VALUE;Cryptanalysis.started.set(true);
        Method method=Cryptanalysis.class.getDeclaredMethod("SA",int.class,CryptanalysisParameters.class,int[].class,double[].class,int[].class,int[].class,double.class,double.class,int.class,ArrayList.class,ArrayList.class,ArrayList.class);
        method.setAccessible(true);
        method.invoke(null,0,parameters,cipher,stats,forced,capacities,100000.0,0.0,rounds,ct,cList,pList);
        Cryptanalysis.started.set(false);
        int[] best=Cryptanalysis.auditBest;if(best==null) throw new IllegalStateException("no mapping captured");
        StringBuilder out=new StringBuilder("{\n\"language\":\"").append(lang).append("\",\n\"seed\":").append(seed).append(",\n\"restarts\":").append(cycles).append(",\n\"rounds\":").append(rounds).append(",\n\"score\":").append(Cryptanalysis.bestOverall).append(",\n\"score_calls\":").append(Cryptanalysis.auditEvaluations).append(",\n\"key\":{");
        for(int c=0;c<best.length;c++) {if(c>0)out.append(',');out.append('"').append(cList.get(c)).append("\":\"").append(best[c]<0?"?":pList.get(best[c])).append('"');}
        out.append("},\n\"fit_decoded\":\"");for(int c:cipher) out.append(best[c]<0?"?":pList.get(best[c]));out.append("\"\n}\n");
        Files.writeString(Path.of(args[7]),out);
        System.out.println("Finished "+args[3]+" scoreCalls="+Cryptanalysis.auditEvaluations);
    }
}
